'use strict';
const test=require('node:test'), assert=require('node:assert/strict'),path=require('node:path');
const {reconcile,bins}=require(path.resolve(__dirname,'..','skills','prompt-audit','scripts','usage.cjs'));
function fixture() {
  const responseRecords={responses:3,input:120,cached:100,output:20};
  const recordsBeforeCompaction={responses:1,input:20,cached:10,output:4};
  return {calls:2,input:100,cached:90,output:16,delayedAcrossSplit:{matches:0},activity:{responseRecords,recordsBeforeCompaction,compactionEvents:1}};
}
test('two streams plus compaction reconcile correctly',()=>{
  assert.equal(reconcile(fixture(),{}).status,'balanced');
});
test('an off-by-one mismatch does not imply extra charges',()=>{
  const w=fixture();w.calls++;
  const r=reconcile(w,{});
  assert.equal(r.status,'difference');
  assert.deepEqual(r.residual,[-1,0,0,0]);
});
test('a token-only difference is still unresolved',()=>{
  const w=fixture();w.cached-=3;
  assert.equal(reconcile(w,{}).status,'difference');
});
test('a missing stream is unknown',()=>{
  const w=fixture();w.activity.responseRecords.responses=0;
  assert.equal(reconcile(w,{}).status,'unavailable');
  assert.equal(reconcile({...fixture(),calls:0},{}).status,'unavailable');
});
test('truncation and delayed records prevent a clean result',()=>{
  assert.equal(reconcile(fixture(),{unreadable:1}).status,'partial');
  const w=fixture();w.delayedAcrossSplit.matches=1;
  assert.equal(reconcile(w,{}).status,'partial');
});
test('invalid split times are rejected',()=>{
  assert.throws(()=>bins(['--from','2026-12-01T09:30']));
  assert.throws(()=>bins(['--from','2026-12-01T09:30Z','--split','2026-12-01T09:30Z','--to','2026-12-02T09:00Z']));
});
