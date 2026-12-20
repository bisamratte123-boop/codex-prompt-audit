'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const {countHistory}=require('../skills/prompt-audit/scripts/history.cjs');
const run=(f)=>countHistory('chatgpt',false,f,1000,2000);
test('follows empty pages, strips text, deduplicates and respects exclusive time boundary',async()=>{
  const pages=[{threads:[],nextCursor:'x'},{threads:[{id:'secret',updatedAt:1,isWork:true,summary:'secret'}],nextCursor:'y'},
   {threads:[{id:'secret'},{id:'secret-2',updatedAt:2}],nextCursor:null}];
  const r=await run(async()=>pages.shift());
  assert.equal(r.exhausted,true);assert.equal(r.total,2);assert.equal(r.duplicates,1);assert.equal(r.updated,1);
  assert.equal(r.pages,3);assert.ok(!JSON.stringify(r).includes('secret'));
});
test('broken inventories cannot imply an empty account',async()=>{
  for(const f of [()=>{throw Error('private')},()=>({threads:[],nextCursor:'loop'}),()=>null,()=>({threads:[]})]){
    const r=await run(f);assert.equal(r.exhausted,false);assert.ok(r.problem);
  }
});
test('a defeated cursor guard cannot make an unbounded query',async()=>{
  let pages=0;const r=await run(()=>({threads:[],nextCursor:String(++pages)}));assert.equal(r.problem,'limit');assert.equal(pages,3);assert.equal(r.exhausted,false);
});
test('only a valid explicit budget can widen a history sample',async()=>{
  let calls=0;
  const sample=n=>countHistory('codex',true,()=>({threads:[],nextCursor:String(++calls)}),1000,2000,n);
  for(const n of [0,-1,1.2,'10',null,101,Infinity])await assert.rejects(sample(n));
  assert.equal(calls,0);
  assert.equal((await sample(5)).pages,5);
  assert.equal((await sample(100)).pages,100);
  assert.equal(calls,105);
});
test('inactive or unrecognised time is never counted as recent',async()=>{
  const r=await run(()=>({threads:[{id:'empty'},{updatedAt:1}],nextCursor:null}));
  assert.equal(r.updated,0);assert.equal(r.invalid,2);
});
