'use strict';
// Type allow-list only. Correlation with the next response is not a causal cost.
const {createHash}=require('node:crypto');
const keys=['input_tokens','cached_input_tokens','output_tokens'];
function counters(b){
  if(!b||keys.some(k=>!Number.isSafeInteger(b[k])||b[k]<0)||b.cached_input_tokens>b.input_tokens)return null;
  return {input:b.input_tokens,cached:b.cached_input_tokens,output:b.output_tokens};
}
const empty=()=>({responses:0,input:0,cached:0,output:0});
function plus(obj,b){obj.responses++;obj.input+=b.input;obj.cached+=b.cached;obj.output+=b.output;}
function state(){
  return {seen:new Set(),seenItems:new Set(),commands:new Map(),buckets:new Map(),
    raw:empty(),compaction:empty(),unassociated:empty(),invalid:0,duplicates:0,compactions:0,conflicts:0};
}
function names(item,s){
  const labs=[];
  switch(item.type){
    case 'CommandExecution':{
      labs.push('tool:shell');
      const cmd=Array.isArray(item.command)?item.command.join(' '):String(item.command??'');
      if(cmd){
        const k=createHash('sha256').update(cmd.trim()).digest('hex');
        s.commands.set(k,(s.commands.get(k)||0)+1);
      }
      // Require a successful read-shaped command. This only indicates a possible skill access.
      if(item.status==='completed'&&/(?:\bGet-Content\b|\bcat\b|\breadFileSync\b|\btype\b)/i.test(cmd)){
        for(const m of cmd.matchAll(/(?:^|[\\/])([a-z0-9_-]{1,64})[\\/]+SKILL\.md\b/gi)){
          const slug=m[1].toLowerCase();
          labs.push('skill-read:'+(['prompt-audit','openai-docs','skill-creator','skill-installer','computer-use','imagegen','documents','pdf','spreadsheets','presentations','google-drive','shopify'].includes(slug)?slug:'other'));
        }
      }
      break;
    }
    case 'McpToolCall':{
      const srv=String(item.server||'').toLowerCase();
      labs.push('server:'+(['codex_app','codex_apps','nim','node_repl','cua_repl'].includes(srv)?srv:'other'));
      const key=String(item.appName||'').toLowerCase().replace(/[^a-z0-9]/g,'');
      if(item.appName||item.connectorId){
        const known=['github','gmail','googledrive','googlecalendar','shopify','elevenlabs','metricool','klaviyo','canva','notion','figma','adobe','aws','nim','slack'];
        labs.push('plugin:'+(known.includes(key)?key:'other'));
      }
      if(srv==='codex_app'&&item.tool==='get_usage_limits')labs.push('tool:usage-meter');
      if(srv==='codex_apps'&&/^github[_-]?(search|fetch)/i.test(item.tool||''))labs.push('tool:github-'+(/^github[_-]?search/i.test(item.tool)?'search':'fetch'));
      break;
    }
    case 'Extension':labs.push('tool:'+({'web.search':'web','image_gen.generation':'image-generation'}[item.kind]||'extension'));break;
    case 'ImageView':labs.push('tool:image-view');break;
    case 'FileChange':labs.push('tool:file-change');break;
    case 'SubAgentActivity':labs.push('agent:activity');break;
  }
  return [...new Set(labs)];
}
function take(s,local,a,owner){
  const v=a.payload;
  if(a.type==='token_usage_record'){
    const b=counters(v.usage);
    if(!b||typeof v.response_id!=='string'||!v.response_id||(v.thread_id&&owner!==v.thread_id)){s.invalid++;local.pending.clear();local.last=null;return;}
    if(s.seen.has(v.response_id)){s.duplicates++;local.pending.clear();local.last=null;return;}
    s.seen.add(v.response_id);plus(s.raw,b);
    if(!local.pending.size)plus(s.unassociated,b);
    for(const k of local.pending)plus(s.buckets.get(k),b);
    local.last=b;local.pending.clear();return;
  }
  if(a.type==='compacted'){
    if(local.last)plus(s.compaction,local.last);
    s.compactions++;local.last=null;local.pending.clear();return;
  }
  if(a.type!=='event_msg')return;
  if(['task_started','task_complete','turn_aborted'].includes(v.type)){local.pending.clear();local.last=null;return;}
  if(v.type==='token_count'&&local.last&&v.info){
    const b=counters(v.info.last_token_usage);
    if(!b||keys2.some(k=>b[k]!==local.last[k]))s.conflicts++;
    local.last=null;return;
  }
  if(v.type!=='item_completed'||!v.item)return;
  const item=v.item;
  if(typeof item.id!=='string'||!item.id||s.seenItems.has(item.id))return;
  s.seenItems.add(item.id);
  for(const label of names(item,s)){
    if(!s.buckets.has(label))s.buckets.set(label,{events:0,failed:0,...empty()});
    const f=s.buckets.get(label);f.events++;
    if(['failed','declined','cancelled','canceled'].includes(item.status))f.failed++;
    local.pending.add(label);
  }
}
const keys2=['input','cached','output'];
function report(s){
  const counts=[...s.commands.values()];
  return {responseRecords:s.raw,compactionEvents:s.compactions,recordsBeforeCompaction:s.compaction,
    withoutPriorTool:s.unassociated,invalid:s.invalid,duplicates:s.duplicates,snapshotDisagreements:s.conflicts,
    repeatedShellCommands:counts.filter(n=>n>1).length,extraIdenticalExecutions:counts.reduce((t,n)=>t+n-1,0),
    maxShellRepetitions:counts.reduce((t,n)=>Math.max(t,n),0),
    overlappingNextResponses:Object.fromEntries([...s.buckets].sort((a,b)=>b[1].events-a[1].events))};
}
module.exports={state,take,report};
