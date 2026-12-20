"""Check scope, counts and evidence types. No files, accounts or network accessed."""
import json
import sys

# Separate questions so an inventory cannot stand in for a review of its contents.
CHAT = "personalization memoryControls memoryReview work dot chatProjects projectRules projectSources gpts chatHistory chatQuality".split()
CODEX = "localDefaults runtime localGuidance localProjects nestedRules skills agents hooks mcp localSchedules localUsage cloudEnvironments cloudRules clients".split()
COMMON = "plugins grants schedules runs dataControls sharing plan meter".split()
BRIDGE = "overlap transfers routing outcomes".split()
EFF = "chatHistory chatQuality localUsage runtime schedules runs plan meter overlap routing outcomes".split()
MODES = {'chatgpt': CHAT+COMMON, 'codex': CODEX+COMMON,
         'ecosystem': CHAT+CODEX+COMMON+BRIDGE, 'workload': EFF,
         'efficiency': ['localGuidance','nestedRules','skills','agents']}
SOURCES = {
    'ui': set(CHAT+COMMON+BRIDGE+'runtime skills agents hooks mcp localSchedules cloudEnvironments cloudRules clients'.split()),
    'tool': set(CHAT+COMMON+BRIDGE+CODEX)-{'localUsage'},
    'file': set(CODEX+['overlap','transfers','routing','outcomes','plugins']),
    'counter': {'localUsage','runtime','meter','routing','overlap'},
    'provided': set(CHAT+CODEX+COMMON+BRIDGE)
}
SUBSTANCE = set('memoryReview projectRules projectSources gpts chatQuality localGuidance nestedRules agents hooks mcp grants runs cloudRules overlap transfers routing outcomes'.split())
REQUIRES = {
    'projectRules':['chatProjects'], 'projectSources':['chatProjects'],
    'nestedRules':['localProjects'], 'runs':['schedules'], 'grants':['plugins'],
    'cloudRules':['cloudEnvironments'], 'chatQuality':['chatHistory'],
    'transfers':['chatProjects','localProjects'], 'overlap':['schedules','localSchedules'],
    'routing':['runtime','chatHistory'], 'outcomes':['chatQuality','localUsage']
}


def require(ok):
    if not ok:
        raise ValueError()


def pairs(items):
    out = {}
    for k,v in items:
        require(k not in out)
        out[k]=v
    return out


def check(mode, records):
    fields = MODES[mode]
    require(type(records) is dict and set(records) <= set(fields))
    status = {k:'unknown' for k in fields}
    for key, row in records.items():
        require(type(row) is list and len(row) == 4)
        source, depth, n, total = row
        require(source in SOURCES and key in SOURCES[source])
        require(depth in ('review','inventory','sample','absent','na'))
        require(type(n) is int and 0 <= n <= 10**8)
        require(total is None or type(total) is int and n <= total <= 10**8)
        if depth in ('absent','na'):
            require(n==total==0 and source not in ('provided','counter'))
            require(key in ('gpts','dot','work','clients','cloudRules','cloudEnvironments','runs',
                            'grants','projectRules','projectSources','nestedRules','plugins','skills',
                            'hooks','mcp','agents','localProjects','localSchedules','chatProjects','schedules'))
            # A documented retirement alone is insufficient for 'na'.
            require(depth!='na' or key in ('gpts','dot','work','clients','cloudRules','cloudEnvironments','runs','grants','projectRules','projectSources','nestedRules'))
            status[key]=depth
        elif total is None or n!=total or not n or depth=='sample' or source=='provided':
            status[key]='partial' if n else 'unknown'
        elif depth=='inventory' and key in SUBSTANCE:
            status[key]='partial'
        else:
            status[key]='checked'
    for child,parent in [('projectRules','chatProjects'),('projectSources','chatProjects'),('nestedRules','localProjects')]:
        if child in records and parent in records:
            a,b=records[child][3],records[parent][3]
            if a is not None and b is not None:
                require(a==b)
            require(records[child][2]<=records[parent][2])
    for k,parents in REQUIRES.items():
        if status.get(k)=='checked' and any(status[p]!='checked' for p in parents if p in fields):
            status[k]='partial'
    groups = {s:[k for k in fields if status[k]==s] for s in ('checked','partial','unknown','absent','na')}
    return {'mode':mode,'areas':len(fields),'gaps':len(groups['unknown'])+len(groups['partial']),
            'scopeOnly':True, **groups}


if __name__=='__main__':
    try:
        _, action, mode = sys.argv
        if action=='plan':
            report=MODES[mode]
        elif action=='check':
            raw=sys.stdin.buffer.read(32769)
            require(len(raw)<=32768)
            report=check(mode,json.loads(raw.decode('utf-8-sig'),object_pairs_hook=pairs))
        else:
            raise ValueError()
        print(json.dumps(report,separators=(',',':')))
    except Exception:
        sys.exit('Invalid coverage. Check mode, evidence type, duplicate keys, counts and scope.')
