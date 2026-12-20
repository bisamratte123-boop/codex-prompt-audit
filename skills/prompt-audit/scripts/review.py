"""Prompt Audit 0.3.0. Score declared evidence. No account calls or data writes."""
import sys, json, re, runpy, hashlib
from datetime import datetime, timezone
from pathlib import Path

legacy = runpy.run_path(str(Path(__file__).with_name("coverage.py")))
MODES = dict(legacy["MODES"])
for name in ("deep","changes","test"):
    MODES[name] = MODES["ecosystem"]
MODES["performance"] = ["chatQuality","localUsage","routing","outcomes"]
# A key means the specified question was investigated. A negative finding counts
# as evidence. Never treat lack of access as a negative answer.
SPEC = {
    "personalization":"instructions style defaults",
    "memoryControls":"enabled contextModes manageAccess",
    "memoryReview":"visibleEntries currency conflicts",
    "work":"availability search network executionBoundary",
    "dot":"availability instructions routines",
    "chatProjects":"enumerated deduplicated memoryMode",
    "projectRules":"fieldsRead meaningCompared overrides",
    "projectSources":"listed versionChecked referencesChecked",
    "gpts":"lifecycle ownership migrationEvidence",
    "chatHistory":"activePages archivePages deduplicated timestamps",
    "chatQuality":"rubric evaluated acceptance rework",
    "localDefaults":"saved resolved agentDefaults",
    "runtime":"activeModel actualEffort overrides",
    "localGuidance":"rootPrecedence limits trust intent",
    "localProjects":"registered rootsChecked exclusions",
    "nestedRules":"branches precedence sizeEffects trust",
    "skills":"discovery duplicates dependencies triggers",
    "agents":"definitions routing limits capabilities",
    "hooks":"declared parsed scope effects",
    "mcp":"declared enabled exposed permissions",
    "localSchedules":"enumerated states targets",
    "localUsage":"boundaries counters compression reconciled",
    "cloudEnvironments":"enumerated runnable pagination",
    "cloudRules":"instructions reviewSettings environmentPolicy",
    "clients":"surfaces versions enforcement",
    "plugins":"connected deduplicated defaultPolicy",
    "grants":"permissions scopes exceptions",
    "schedules":"enumerated states zones targets",
    "runs":"lastStatus executionEvidence deliveryEvidence",
    "dataControls":"training network search retention",
    "sharing":"sharedLinks projectAccess audience",
    "plan":"tier entitlements constraints",
    "meter":"bucket duration reset interpretation",
    "overlap":"identity trigger target sideEffects",
    "transfers":"sameWorkflow revision permissions handover",
    "routing":"taskClass actualRoute alternatives quality",
    "outcomes":"matchedWork accepted effort measuredCost controls"
}
SPEC = {k:v.split() for k,v in SPEC.items()}
if set(SPEC)!=set(MODES["ecosystem"]) or len(SPEC)!=37:
    raise RuntimeError("Catalog mismatch")

SAMPLEABLE = set("chatQuality memoryReview projectRules projectSources localGuidance nestedRules skills agents hooks mcp runtime cloudRules clients grants runs sharing overlap transfers routing outcomes".split())
EMPTY = set("dot chatProjects projectRules projectSources gpts chatHistory localProjects nestedRules skills agents hooks mcp localSchedules cloudEnvironments cloudRules plugins grants schedules runs sharing overlap".split())
NA = set("dot gpts work clients cloudRules cloudEnvironments runs grants projectRules projectSources nestedRules agents mcp hooks transfers overlap".split())
BLOCK = {"no_access","unsupported","permission","unavailable_client","retired_unconfirmed","unavailable_history"}
WAIT = {"no_pair","not_yet_run","no_acceptance","missing_measurement","unreconciled","missing_snapshot","no_delivery_record"}
LIMIT = {"sample_only","limited_scope","missing_detail","conflict","scan_limit","stale","incomplete_list"}
DEPEND = {
 "projectRules":["chatProjects"],"projectSources":["chatProjects"],
 "nestedRules":["localProjects"],"grants":["plugins"],"runs":["schedules"],
 "cloudRules":["cloudEnvironments"],"overlap":["schedules","localSchedules"],
 "transfers":["localProjects","chatProjects"],"routing":["runtime"],
 "outcomes":["chatQuality"]
}
# Invalidation is wider than verification dependencies. A matched task can be
# evaluated on its own, independent of a full history census.
AFFECTED = dict(DEPEND)
AFFECTED.update({
 "chatQuality":["chatHistory","personalization","projectRules","memoryControls"],
 "runtime":["localDefaults","agents","clients"],
 "memoryReview":["memoryControls"], "localGuidance":["localProjects","localDefaults"],
 "nestedRules":["localProjects","localGuidance"],"skills":["localProjects","localGuidance"],
 "agents":["localGuidance"],"hooks":["localGuidance"],"mcp":["localDefaults","plugins"],
 "transfers":["projectSources","projectRules","nestedRules","grants","cloudRules"],
 "routing":["runtime","cloudRules","work","chatQuality","plan"],
 "outcomes":["chatQuality","localUsage","routing","meter","transfers"],
 "overlap":["schedules","localSchedules","runs","transfers"]
})
def require(ok):
    if not ok:
        raise ValueError("invalid evidence")
def count(n):
    return type(n) is int and 0<=n<=100000000
def labels(x,allowed):
    return type(x) is list and all(type(z) is str and z in allowed for z in x) and len(set(x))==len(x)
def stamp(t):
    require(type(t) is str and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ",t))
    return datetime.strptime(t,"%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
def digest(obj):
    return hashlib.sha256(json.dumps(obj,separators=(",",":"),sort_keys=True).encode()).hexdigest()

def assess(k,row):
    require(type(row) is dict and set(row)<=
            {"source","done","total","checks","reason","sample","absence","issues","fingerprint"})
    s=row.get("source")
    n=row.get("done",0)
    t=row.get("total")
    flags=row.get("checks",[])
    issues=row.get("issues",0)
    reason=row.get("reason")
    require(count(n) and count(issues) and (t is None or count(t) and n<=t))
    require(labels(flags,SPEC[k]))
    require(s is None or s in legacy["SOURCES"] and k in legacy["SOURCES"][s])
    require(reason is None or reason in BLOCK|WAIT|LIMIT)
    require(not n or (s is not None and flags))
    require(n or not (flags or issues or "sample" in row))
    need=[v for v in SPEC[k] if v not in flags]
    fingerprint=row.get("fingerprint")
    if "fingerprint" in row:
        require(n and s=="file" and type(fingerprint) is str and re.fullmatch(r"[a-f0-9]{64}",fingerprint))
    result={"done":n,"total":t,"depth":len(flags),"required":len(SPEC[k]),"missing":need,
            "issues":issues,"source":s,"reason":reason}
    if "absence" in row:
        require(n==t==0 and s in {"tool","ui","file"} and not reason)
        a=row["absence"]
        require((a=="complete_empty" and k in EMPTY) or (a in ("inapplicable","retired_confirmed") and k in NA))
        require(a!="retired_confirmed" or k=="gpts")
        result.update(status="verified" if a=="complete_empty" else "not_applicable",basis=a,missing=[])
        return result
    if "sample" in row:
        p=row["sample"]
        require(k in SAMPLEABLE and type(p) is dict and set(p)=={"method","prior","strata","covered","reviewed"})
        require(p["method"] in {"random","stratified","systematic","paired"})
        require(all(type(p[j]) is bool for j in ("prior","reviewed")))
        require(count(p["strata"]) and count(p["covered"]) and 0<p["covered"]<=p["strata"] and p["covered"]<=n)
        require(t is not None and 0<n<t)
        require(p["method"]!="stratified" or p["strata"]>1)
        result["sample"]=dict(p)
    if reason in BLOCK:
        status="blocked"
    elif reason in WAIT:
        status="awaiting"
    elif not n or s=="provided" or need or reason in LIMIT or t is None:
        status="partial"
    elif "sample" in row:
        status="sampled" if p["prior"] and p["reviewed"] and p["covered"]==p["strata"] and n>=2 else "partial"
    else:
        status="verified" if n==t else "partial"
    result["status"]=status
    return result

def evaluate(doc,mode):
    require(type(doc) is dict and set(doc)=={"asOf","kind","records"})
    stamp(doc["asOf"])
    require(doc["kind"] in {"live","fixture"})
    rows=doc["records"]
    fields=MODES[mode]
    require(type(rows) is dict and set(rows)<=set(fields))
    results={k:assess(k,rows.get(k,{})) for k in fields}
    for k,parent in [("projectRules","chatProjects"),("projectSources","chatProjects"),("nestedRules","localProjects")]:
        if k in rows and parent in rows:
            a,b=results[k],results[parent]
            if a["total"] is not None and b["total"] is not None:
                require(a["total"]==b["total"])
            # A blocked census can coexist with a partial, independently inspected project.
            if b["total"] is not None or b["done"]:
                require(a["done"]<=b["done"])
    for k in fields:
        r=results[k]
        if r["status"] not in ("verified","sampled") or "basis" in r:continue
        for parent in DEPEND.get(k,[]):
            if parent not in fields:continue
            base=results[parent]
            if base["status"]=="sampled" and k in SAMPLEABLE and k=="outcomes":
                r["status"]="sampled"
            elif base["status"]!="verified" or base.get("basis")=="complete_empty":
                r["status"]="partial"
                r["reason"]="dependency"
                r.setdefault("dependsOn",[]).append(parent)
    groups={s:[k for k in fields if results[k]["status"]==s] for s in
            ("verified","sampled","partial","awaiting","blocked","not_applicable")}
    return {"version":"0.3.0","mode":mode,"kind":doc["kind"],"asOf":doc["asOf"],
        "areas":len(fields),"omitted":[k for k in fields if k not in rows],"groups":groups,"areasDetail":results}

def changes(old,new):
    a,b=evaluate(old,"deep"),evaluate(new,"deep")
    require(old["kind"]==new["kind"] and stamp(old["asOf"])<stamp(new["asOf"]))
    compare={"changed":[],"stableFileEvidence":[],"needsRefresh":[],"affected":[]}
    for k in SPEC:
        before,after=old["records"].get(k),new["records"].get(k)
        if before is None or after is None:
            compare["needsRefresh"].append(k)
        elif digest(before)!=digest(after):
            compare["changed"].append(k)
        elif "fingerprint" in after and b["areasDetail"][k]["status"]=="verified":
            compare["stableFileEvidence"].append(k)
        else:compare["needsRefresh"].append(k)
    dirty=set(compare["changed"])
    while True:
        updated=dirty|{k for k,deps in AFFECTED.items() if dirty.intersection(deps)}
        if dirty==updated:break
        dirty=updated
    compare["affected"]=sorted(dirty-set(compare["changed"]))
    compare["stableFileEvidence"]=[k for k in compare["stableFileEvidence"] if k not in dirty]
    compare["open"]=sum((b["groups"][k] for k in ("partial","blocked","awaiting")),[])
    return compare

def example(k):
    source=next(s for s in ("ui","tool","file","counter") if k in legacy["SOURCES"][s])
    return {"source":source,"done":4,"total":4,"checks":SPEC[k].copy()}

def exercise():
    # Offline decision checks, independent of account content.
    doc={"asOf":"2026-01-01T00:00:00Z","kind":"fixture","records":{k:example(k) for k in SPEC}}
    require(len(evaluate(doc,"deep")["groups"]["verified"])==37)
    done={}
    for k in SPEC:
        d=example(k)
        require(assess(k,d)["status"]=="verified")
        for key in SPEC[k]:
            r=assess(k,dict(d,checks=[v for v in SPEC[k] if v!=key]))
            require(r["status"]=="partial" and key in r["missing"])
        require(assess(k,dict(d,done=1))["status"]=="partial")
        require(assess(k,dict(d,issues=1))["issues"]==1)
        require(assess(k,{"reason":"permission"})["status"]=="blocked")
        require(assess(k,{"reason":"missing_measurement"})["status"]=="awaiting")
        require(assess(k,dict(d,source="provided"))["status"]=="partial")
        require(assess(k,{})["status"]=="partial")
        done[k]=7+len(SPEC[k])
    return {"kind":"fixture","areas":len(done),"assertions":sum(done.values())+1,"perArea":done}

def parse(raw):
    require(len(raw)<=262144)
    return json.loads(raw.decode("utf-8-sig"),object_pairs_hook=legacy["pairs"])

if __name__=="__main__":
    try:
        _, action, mode=sys.argv
        require(mode in MODES)
        if action=="plan":
            reply={k:SPEC[k] for k in MODES[mode]}
        elif action=="test" and mode=="test":reply=exercise()
        elif action=="check":
            reply=evaluate(parse(sys.stdin.buffer.read(262145)),mode)
        elif action=="diff" and mode=="changes":
            items=parse(sys.stdin.buffer.read(262145))
            require(type(items) is list and len(items)==2)
            reply=changes(*items)
        else:raise ValueError()
        print(json.dumps(reply,separators=(",",":")))
    except Exception:
        sys.exit("Evidence rejected. Check mode, timestamp, counts, origin, criteria and scope.")
