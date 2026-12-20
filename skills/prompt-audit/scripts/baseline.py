"""Anonymous, append-only local checkpoints. Saves only on an explicit save command."""
import sys, os, json, stat, runpy, re
from pathlib import Path
R=runpy.run_path(str(Path(__file__).with_name("review.py")))
require=R["require"]
V="0.3.0"  # Checkpoint schema. Preserve existing files across skill updates.
def storage():
    return Path.home()/"Documents"/"Codex"/"Workspace Care"/"Prompt-Audit" if os.name=="nt" else Path.home()/".local"/"state"/"prompt-audit"

def safe(item,folder):
    a=item.lstat()
    require(not stat.S_ISLNK(a.st_mode) and not (getattr(a,"st_file_attributes",0)&0x400))
    require(stat.S_ISDIR(a.st_mode) if folder else stat.S_ISREG(a.st_mode) and a.st_nlink==1)
    if not folder:require(a.st_size<=262144)

def make(payload):
    require(type(payload) is dict and set(payload)=={"evidence","inventory"})
    doc=payload["evidence"]
    report=R["evaluate"](doc,"deep")
    require(doc["kind"]=="live" and not report["omitted"])
    require(R["stamp"](doc["asOf"])<=R["datetime"].now(R["timezone"].utc))
    inv=payload["inventory"]
    require(type(inv) is dict and type(inv.get("sources")) is list and 2<=len(inv["sources"])<=102)
    rows=[]
    for i,t in enumerate(inv["sources"]):
        require(t.get("index")==i and t["scope"]==("home" if i==0 else "personal" if i==1 else "project"))
        st=t["status"]
        require(st in ("inventory","partial","absent","unavailable","duplicate","excluded"))
        entry={"scope":t["scope"],"status":st}
        if st in ("partial","inventory"):
            d=t["deep"]
            require(re.fullmatch("[a-f0-9]{64}",d["fingerprint"]) and R["count"](d["fingerprint_files"]))
            require(type(d["fingerprint_complete"]) is bool)
            entry.update(digest=d["fingerprint"],files=d["fingerprint_files"],
                         complete=d["fingerprint_complete"] and st=="inventory")
        rows.append(entry)
    # Reconstruct whitelisted keys rather than serialising inventory or untrusted input.
    return {"version":V,"evidence":doc,"roots":rows}

def validate(obj):
    require(type(obj) is dict and set(obj)=={"version","evidence","roots"} and obj["version"]==V)
    require(type(obj["roots"]) is list and len(obj["roots"])<=102)
    inputs=[]
    for i,x in enumerate(obj["roots"]):
        t={"index":i,"scope":x["scope"],"status":x["status"]}
        if "digest" in x:t["deep"]={"fingerprint":x["digest"],"fingerprint_files":x["files"],"fingerprint_complete":x["complete"]}
        inputs.append(t)
    require(make({"evidence":obj["evidence"],"inventory":{"sources":inputs}})==obj)

def compare(a,b):
    validate(a)
    validate(b)
    ret=R["changes"](a["evidence"],b["evidence"])
    prior=[(x["scope"],x["digest"]) for x in a["roots"] if x.get("complete")]
    review,unchanged=[],[]
    for i,x in enumerate(b["roots"]):
        key=(x["scope"],x.get("digest"))
        if x.get("complete") and key in prior:
            unchanged.append(i)
            prior.remove(key)
        elif x.get("scope")!="personal" or x["status"]!="absent":
            review.append(i)
    if 0 in review or any(t[0]=="home" for t in prior):
        review=sorted(set(review+list(range(2,len(b["roots"])))))
    missing=any(not x.get("complete") and (x["scope"],x["status"])!=("personal","absent") for x in a["roots"])
    ret.update(priorIncomplete=missing,previousAsOf=a["evidence"]["asOf"],
        matchingContent=unchanged,reviewRoots=review,unmatchedPriorDigests=len(prior))
    if review or prior or missing:
        ret["affected"]=sorted(set(ret["affected"])|set("localDefaults localGuidance nestedRules agents skills hooks mcp localSchedules runtime overlap routing transfers outcomes".split()))
        ret["stableFileEvidence"]=[]
    return ret

def run(action,payload=None,folder=None):
    require(action in ("status","changes","save"))
    current=None if action=="status" else make(payload)
    folder=folder or storage()
    require(folder.is_absolute() and not str(folder).startswith(("\\\\","//")))
    for part in [*reversed(folder.parents),folder]:
        if not os.path.lexists(part):
            if action!="save":return {"status":"no_baseline"}
            part.mkdir(mode=0o700)
        safe(part,True)
    files=sorted(p for p in folder.iterdir() if re.fullmatch(r"v030-\d{8}T\d{6}Z\.json",p.name))
    if files:
        f=files[-1]
        safe(f,False)
        with f.open("rb") as stream:
            require(os.path.samestat(f.lstat(),os.fstat(stream.fileno())))
            old=R["parse"](stream.read(262145))
        validate(old)
        require(f.name==filename(old))
        if action=="status":return {"status":"available"}
        result=compare(old,current)
    else:result={"status":"no_baseline"}
    if action=="save":
        b=json.dumps(current,separators=(",",":"),sort_keys=True).encode()
        require(len(b)<=262144)
        target=folder/filename(current)
        fd=os.open(target,os.O_CREAT|os.O_WRONLY|os.O_EXCL,0o600)
        with os.fdopen(fd,"wb") as f:
            f.write(b)
            f.flush()
            os.fsync(f.fileno())
        safe(target,False)
        require(target.read_bytes()==b)
        result["saved"]=True
    return result

def filename(obj):
    return "v030-"+obj["evidence"]["asOf"].replace("-","").replace(":","")+".json"

if __name__=="__main__":
    try:
        require(len(sys.argv)==2 and sys.argv[1] in ("status","save","changes"))
        payload=None if sys.argv[1]=="status" else R["parse"](sys.stdin.buffer.read(262145))
        print(json.dumps(run(sys.argv[1],payload),separators=(",",":")))
    except Exception:
        sys.exit("Checkpoint rejected. Check timestamp ordering, schema, path and file safety.")
