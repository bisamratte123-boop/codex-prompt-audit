'use strict';
// Counters only. No commands, content, names, paths, IDs or error details in the report.
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const readline = require('node:readline');
const activity = require('./activity.cjs');
const iso = t => new Date(t).toISOString();
const nonneg = n => Number.isSafeInteger(n) && n >= 0;
function bins(args, now=Date.now()) {
  let opts = {};
  for(let i=0;i<args.length;i+=2) {
    const key=args[i], val=args[i+1];
    if(!['--from','--to','--split'].includes(key) || key in opts ||
       !/^\d{4}-\d\d-\d\dT\d\d:\d\d(:\d\d(\.\d{1,3})?)?(Z|[+-]\d\d:\d\d)$/.test(val) ||
       !Number.isFinite(Date.parse(val))) throw Error('range');
    opts[key]=Date.parse(val);
  }
  const end=opts['--to']??now, start=opts['--from']??end-86400000;
  const edges=[start,...('--split' in opts?[opts['--split']]:[]),end];
  if(edges.some((x,i)=>i && x<=edges[i-1])) throw Error('range');
  return edges.slice(1).map((to,i)=>({from:edges[i],to,events:[],repeats:0,invalid:0,gaps:0}));
}
function* collect(dir, info, start) {
  let list;
  try {
    if(fs.lstatSync(dir).isSymbolicLink()){info.skippedLinks++;return;}
    list=fs.readdirSync(dir,{withFileTypes:true});
  } catch(e) {if(e.code!=='ENOENT') info.unreadable++;return;}
  for(const f of list){
    const name=path.join(dir,f.name);
    if(f.isSymbolicLink()){info.skippedLinks++;continue;}
    if(f.isDirectory()){yield* collect(name,info,start); continue;}
    if(!f.isFile() || !/^rollout-.*\.jsonl$/.test(f.name)) continue;
    try {
      const st=fs.statSync(name);
      // Windows may defer mtime while a file is open. Check recent tails as well.
      if(Math.max(st.birthtimeMs,st.mtimeMs)<start-86400000){
        const fd=fs.openSync(name,'r');
        let match;
        try{
          for(const n of [4096,262144]){
            const b=Buffer.alloc(Math.min(st.size,n));
            fs.readSync(fd,b,0,b.length,st.size-b.length);
            match=[...b.toString().matchAll(/(?:^|\n)\{"timestamp":"([\dT:Z.-]+)"/g)].at(-1);
            if(match || st.size<=n)break;
          }
        }finally{fs.closeSync(fd);}
        if(match && Date.parse(match[1])<start){info.older++;continue;}
        if(!match){info.unknownTail++;continue;}
      }
      yield name;
    }catch{info.unreadable++;}
  }
}
const safeModel=m=>/^gpt-\d+(?:\.\d+)?-(?:sol|luna|terra|astra)$|^codex-auto-review$/.test(m)?m:'other';
const safeEffort=e=>['minimal','low','medium','high','xhigh','max','ultra','persistent'].includes(e)?e:'unknown';
function summary(g){
  const a={calls:g.length,input:0,cached:0,uncached:0,output:0,reasoning:0,peakInput:0};
  for(const x of g) {
    a.input+=x.i;a.cached+=x.c;a.uncached+=x.i-x.c;a.output+=x.o;
    a.reasoning+=x.r;a.peakInput=Math.max(a.peakInput,x.i);
  }
  return a;
}
function group(items,key){
  const groups=new Map();
  for(const x of items){const k=key(x); if(!groups.has(k))groups.set(k,[]);groups.get(k).push(x);}
  return [...groups].map(([k,g])=>[k,summary(g)]).sort((a,b)=>b[1].calls-a[1].calls);
}
function format(w,parents) {
  const e=w.events.sort((a,b)=>a.t-b.t);
  const root=id=>{
    const visited=new Set();
    while(parents.has(id)&&!visited.has(id)){visited.add(id);id=parents.get(id);}
    return id;
  };
  const threads=group(e,x=>x.id),families=group(e,x=>root(x.id));
  const metered=e.filter(x=>x.meter);
  const mark=x=>x?{time:iso(x.t),...x.meter}:null;
  return {from:iso(w.from),to:iso(w.to),first:e.length?iso(e[0].t):null,last:e.length?iso(e.at(-1).t):null,
    ...summary(e),threads:threads.length,linkedGroups:families.length,
    peakThreadsInSameMinute:minuteCounts(e).reduce((a,b)=>Math.max(a,b),0),
    largestThread:threads[0]?.[1]??null,largestLinkedGroup:families[0]?.[1]??null,
    byModel:Object.fromEntries(group(e,x=>x.model+'/'+x.effort)),
    byOrigin:Object.fromEntries(group(e,x=>x.origin)),
    meterFirst:mark(metered[0]),meterLast:mark(metered.at(-1)),
    repeatedSnapshots:w.repeats,invalidCounters:w.invalid,cumulativeMismatches:w.gaps,
    delayedAcrossSplit:w.crossings,activity:activity.report(w.activity)};
}
function minuteCounts(e){
  const map=new Map();
  for(const x of e){const m=Math.floor(x.t/60000); if(!map.has(m))map.set(m,new Set());map.get(m).add(x.id);}
  return [...map.values()].map(s=>s.size);
}
async function audit(home,windows){
  for(const w of windows){
    w.activity=activity.state();
    w.pairing=new Map();
    w.crossings={matches:0,input:0,cached:0,output:0,maxDelayMs:0};
  }
  const info={filesScanned:0,older:0,unknownTail:0,skippedLinks:0,unreadable:0,malformed:0};
  const seen=new Set(),parents=new Map();
  for(const sub of ['sessions','archived_sessions']){
    for(const file of collect(path.join(home,sub),info,windows[0].from)) {
      let id=path.basename(file),origin='main',model='unknown',effort='unknown',prev=null,hasMeta=false;
      let source,recent=null;
      const history=windows.map(()=>({pending:new Set(),last:null}));
      try{
        info.filesScanned++;
        source=fs.createReadStream(file,{encoding:'utf8'});
        const rl=readline.createInterface({input:source,crlfDelay:Infinity});
        for await(const line of rl){
          if(!/"type"\s*:\s*"(?:session_meta|turn_context|event_msg|token_usage_record|compacted)"/.test(line.slice(0,125)))continue;
          if(!/"(?:token_count|turn_context|session_meta|item_completed|token_usage_record|compacted|task_started|task_complete|turn_aborted)"/.test(line.slice(0,280)))continue;
          let a;
          try{a=JSON.parse(line);}catch{info.malformed++;continue;}
          const v=a?.payload;
          if(!v)continue;
          if(a.type==='session_meta' && typeof v.id==='string'){
            if(!hasMeta){
              id=v.id;hasMeta=true;
              const pid=v.source?.subagent?.thread_spawn?.parent_thread_id??v.forked_from_id;
              if(typeof pid==='string' && pid!==id)parents.set(id,pid);
              if(v.forked_from_id)origin='branch';
              else if(v.source?.subagent)origin='subagent';
            } else if(v.id!==id && !parents.has(id)){parents.set(id,v.id);origin='branch';}
            continue;
          }
          if(a.type==='turn_context'){model=safeModel(v.model);effort=safeEffort(v.effort);continue;}
          const stamp=Date.parse(a.timestamp),bi=windows.findIndex(z=>stamp>=z.from&&stamp<z.to);
          if(bi!==-1){
            const window=windows[bi],ctx=history[bi],last=ctx.last;
            activity.take(window.activity,ctx,a,id);
            if(a.type==='token_usage_record' && ctx.last)track(window,id,ctx.last,1);
            if(a.type==='compacted' && last)track(window,id,last,-1);
          }
          if(a.type==='token_usage_record')recent=v.thread_id===id?{bi,stamp,u:v.usage}:null;
          if(a.type==='compacted'||(a.type==='event_msg'&&['task_started','turn_aborted','task_complete'].includes(v.type)))recent=null;
          if(a.type!=='event_msg'||v.type!=='token_count'||!v.info)continue;
          const t=Date.parse(a.timestamp),w=windows.find(z=>t>=z.from&&t<z.to);
          if(!Number.isFinite(t)){info.malformed++;continue;}
          const b=v.info.last_token_usage,total=v.info.total_token_usage?.total_tokens;
          const prior=prev;
          if(nonneg(total))prev=total;
          if(!w)continue;
          if(!b||![b.input_tokens,b.cached_input_tokens,b.output_tokens].every(nonneg)||
             b.cached_input_tokens>b.input_tokens||!nonneg(total)){w.invalid++;continue;}
          if(total===prior || !total){w.repeats++;continue;}
          const key=JSON.stringify([id,t,total]);
          if(seen.has(key)){w.repeats++;continue;}
          seen.add(key);
          track(w,id,{input:b.input_tokens,cached:b.cached_input_tokens,output:b.output_tokens},-1);
          if(recent&&recent.bi>=0&&recent.bi<bi&&recent.stamp<=t&&
             ['input_tokens','cached_input_tokens','output_tokens','total_tokens'].every(k=>recent.u?.[k]===b[k])){
            w.crossings.matches++;w.crossings.input+=b.input_tokens;w.crossings.cached+=b.cached_input_tokens;
            w.crossings.output+=b.output_tokens;w.crossings.maxDelayMs=Math.max(w.crossings.maxDelayMs,t-recent.stamp);
          }
          recent=null;
          if(prior!==null && total-prior!==(b.total_tokens??b.input_tokens+b.output_tokens))w.gaps++;
          const r=v.rate_limits?.primary;
          const meter=v.rate_limits?.limit_id==='codex' && nonneg(r?.used_percent) && r.used_percent<=100 && nonneg(r.window_minutes) && nonneg(r.resets_at)
            ? {usedPercent:r.used_percent,minutes:r.window_minutes,reset:r.resets_at}:null;
          w.events.push({t,id,origin,model,effort,i:b.input_tokens,c:b.cached_input_tokens,o:b.output_tokens,
            r:nonneg(b.reasoning_output_tokens)?b.reasoning_output_tokens:0,meter});
        }
      }catch{info.unreadable++;}finally{source?.destroy();}
    }
  }
  return {coverage:info,windows:windows.map(w=>{
    const out=format(w,parents);
    out.pairing=unpaired(w.pairing);
    out.reconciliation=reconcile(out,info);
    return out;
  })};
}
// Multiset by thread and exact counts. No content, identifiers or hashes in the output.
// Repeated equal sizes can match by coincidence. A match only supports consistency.
function track(w,owner,b,sign){
  const key=JSON.stringify([owner,b.input,b.cached,b.output]);
  const delta=(w.pairing.get(key)??0)+sign;
  if(delta)w.pairing.set(key,delta);else w.pairing.delete(key);
}
function unpaired(m){
  const result={recordOnly:0,snapshotOnly:0};
  for(const d of m.values())if(d>0)result.recordOnly+=d;else result.snapshotOnly-=d;
  return result;
}
// The streams overlap. Compare only, never combine them into a cost.
function reconcile(w,info){
  const a=w.activity,r=a.responseRecords,c=a.recordsBeforeCompaction;
  const incomplete=!!(info.unknownTail||info.skippedLinks||info.unreadable||info.malformed||
    w.invalidCounters||w.cumulativeMismatches||a.snapshotDisagreements||a.invalid||
    w.delayedAcrossSplit.matches||a.compactionEvents!==c.responses||
    w.pairing?.recordOnly||w.pairing?.snapshotOnly);
  if(!r.responses||!w.calls)return {status:'unavailable',incomplete:true};
  const residual=[r.responses-w.calls-c.responses,...['input','cached','output'].map(k=>r[k]-w[k]-c[k])];
  const valid=residual.every(Number.isSafeInteger);
  const status=!valid||residual.some(n=>n!==0)?'difference':incomplete?'partial':'balanced';
  return {status,incomplete,residual:valid?residual:null};
}
function brief(r){
  return {coverage:r.coverage,legend:'rows: calls,uncached,cached,output. Activity overlaps: events,failed,next responses. Quality and billing unknown.',
    windows:r.windows.map(w=>{
      const a=w.activity,pack=z=>z?[z.calls??z.responses,z.input-z.cached,z.cached,z.output]:null;
      const group=g=>Object.fromEntries(Object.entries(g).map(([k,v])=>[k,pack(v)]));
      const mark=m=>m?[m.usedPercent,m.minutes,m.reset,m.time]:null;
      return {from:w.from,to:w.to,first:w.first,last:w.last,snapshots:pack(w),peakInput:w.peakInput,
        threads:w.threads,peakThreadsInSameMinute:w.peakThreadsInSameMinute,largest:pack(w.largestThread),linked:pack(w.largestLinkedGroup),
        models:group(w.byModel),origin:group(w.byOrigin),records:pack(a.responseRecords),compression:pack(a.recordsBeforeCompaction),
        compactions:a.compactionEvents,unassociated:pack(a.withoutPriorTool),repeats:w.repeatedSnapshots,recordDuplicates:a.duplicates,
        gaps:w.cumulativeMismatches,conflicts:a.snapshotDisagreements,invalid:w.invalidCounters+a.invalid,
        extraIdenticalShell:a.extraIdenticalExecutions,activity:Object.fromEntries(Object.entries(a.overlappingNextResponses).map(([k,v])=>[k,[v.events,v.failed,v.responses]])),
        pairing:w.pairing,reconciliation:w.reconciliation,delayedAcrossSplit:w.delayedAcrossSplit,meters:[mark(w.meterFirst),mark(w.meterLast)]};
    })};
}
module.exports={audit,bins,brief,reconcile};
if(require.main===module){
  (async()=>{
    const args=process.argv.slice(2),short=args[0]==='--brief';
    const report=await audit(process.env.CODEX_HOME||path.join(os.homedir(),'.codex'),bins(short?args.slice(1):args));
    console.log(JSON.stringify(short?brief(report):report));
  })()
    .catch(()=>{console.error('Audit unavailable. Check access and ordered --from, --split, --to ISO timestamps with zones.');process.exitCode=1;});
}
