'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),p=require('node:path');
const {audit,bins}=require('../skills/prompt-audit/scripts/usage.cjs');
async function collect(t,a,b,compressed=false){
  const dir=fs.mkdtempSync(p.join(__dirname,'tmp-pair-'));
  const files=p.join(dir,'sessions');
  fs.mkdirSync(files);
  const name=p.join(files,'rollout-example.jsonl');
  t.after(()=>{fs.unlinkSync(name);fs.rmdirSync(files);fs.rmdirSync(dir)});
  let rows=[];
  const usage=n=>({input_tokens:n,cached_input_tokens:0,output_tokens:1,total_tokens:n+1});
  const row=(type,payload)=>rows.push(JSON.stringify({timestamp:'2026-02-20T00:01:00Z',type,payload}));
  row('session_meta',{id:'private'});
  for(const [i,n] of a.entries()){
    row('token_usage_record',{response_id:'resp'+i,thread_id:'private',usage:usage(n)});
    if(compressed&&i===0)row('compacted',{});
  }
  let total=0;
  for(const n of b){total+=n+1;row('event_msg',{type:'token_count',info:{last_token_usage:usage(n),total_token_usage:{total_tokens:total}}})}
  fs.writeFileSync(name,rows.join('\n'));
  const out=await audit(dir,bins(['--from','2026-02-20T00:00Z','--to','2026-02-20T00:10Z']));
  assert.ok(!JSON.stringify(out).includes('private'));
  return out.windows[0];
}
test('equal grand totals cannot hide unmatched entries',async t=>{
  const r=await collect(t,[10,20],[11,19]);
  assert.deepEqual(r.reconciliation.residual,[0,0,0,0]);
  assert.deepEqual(r.pairing,{recordOnly:2,snapshotOnly:2});
  assert.equal(r.reconciliation.status,'partial');
});
test('compression is removed once from pairing',async t=>{
  const r=await collect(t,[12,20],[20],true);
  assert.deepEqual(r.pairing,{recordOnly:0,snapshotOnly:0});
  assert.equal(r.reconciliation.status,'balanced');
});
test('identical sizes with different multiplicity stay unresolved',async t=>{
  const r=await collect(t,[20],[20,20]);assert.equal(r.pairing.snapshotOnly,1);
  assert.equal(r.reconciliation.status,'difference');
});
