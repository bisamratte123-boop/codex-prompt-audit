'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const {spawnSync} = require('node:child_process');
const {resolve} = require('node:path');
const {net} = require('../skills/prompt-audit/scripts/net.cjs');
const {evaluate} = require('../skills/prompt-audit/scripts/performance.cjs');

function fixture() {
  const price = {unit:'credit', priceBasis:'rates1', kind:'estimate'};
  const side = (inputTokens, total) => ({
    task:'fixture-1', rubric:'fixture-gate', accepted:true, reviewed:true, allAttempts:true,
    quality:{correctness:true, completeness:true, verification:true, permissions:true, safety:true},
    conditions:{model:'aliasM', effort:'medium', speed:'s1', access:'tools1', environment:'fixture', inputRevision:'record1'},
    metrics:{inputTokens, cachedInputTokens:50, outputTokens:10, branches:1},
    cost:{...price,total,verified:true,complete:true},
    toolEventsComplete:true,toolEvents:[{operation:'read1',branch:'lead',start:4,end:5}]
  });
  const pair = {comparable:true, instructionsOnly:true, materialRegression:false,
    before:side(1000,1),after:side(400,0.4)};
  pair.before.toolEvents.push({operation:'read1',branch:'specialist',start:1,end:3});
  pair.before.metrics.branches=2;
  return {comparison:'before_after', evidence:'synthetic',pairs:[pair],
    overhead:{...price,complete:true, distinct:true, sameConditions:true,
      audit:{tokens:40,cost:0.1},implementation:{tokens:30,cost:0.03},validation:{tokens:20,cost:0.02}}};
}
test('serial handoff repeats count even with unordered events and no overlap',()=>{
  const x=net(fixture(),true);
  assert.equal(x.status,'positive_fixture_only');
  assert.equal(x.tokens.netSaved,510);
  assert.equal(x.observed.serialCrossBranchRepeats.before,1);
  assert.equal(x.observed.overlappingRepeatEvents.before,0);
  assert.equal(x.observed.crossBranchRepeatedEvents.after,0);
  assert.equal(x.cacheShare.after,0.125);
  assert.ok(!/aliasM|read1|specialist|record1/.test(JSON.stringify(x)));
});
test('identical operation on changed inputs uses a new revision',()=>{
  const f=fixture();f.pairs[0].before.toolEvents[0].operation='read2';
  assert.equal(net(f,true).observed.repeatedEvents.before,0);
});
test('overlapping work, same-branch repeats and serial repeats are distinct',()=>{
  const f=fixture(),b=f.pairs[0].before;
  b.toolEvents.push({operation:'read1',branch:'specialist',start:1.5,end:2});
  b.toolEvents.push({operation:'read1',branch:'other',start:1.8,end:2.4});
  const r=evaluate(f).metrics;
  assert.equal(r.repeatedEvents.before,3);
  assert.equal(r.crossBranchRepeatedEvents.before,2);
  assert.equal(r.serialCrossBranchRepeats.before,1);
  assert.equal(r.overlappingRepeatPairs.before,2);
});
test('a partial trace cannot be represented as zero or replaced by claimed counts',()=>{
  const f=fixture(),a=f.pairs[0].after;
  a.toolEventsComplete=false;a.metrics.repeatedEvents=0;
  assert.equal(net(f,true).observed.repeatedEvents,null);
});
test('unknown or different routing, access and input conditions prevent attribution',()=>{
  for(const key of Object.keys(fixture().pairs[0].before.conditions)){
    const f=fixture();f.pairs[0].before.conditions[key]='changed';
    assert.equal(net(f,true).status,'withheld');
    delete f.pairs[0].after.conditions[key];delete f.pairs[0].before.conditions[key];
    assert.equal(net(f,true).status,'withheld');
  }
  const f=fixture();delete f.pairs[0].instructionsOnly;
  assert.equal(net(f,true).reason,'multiple_changes_or_unknown');
});
test('retain required checks, accounting, unsuccessful trials and setup costs',()=>{
  for (const key of Object.keys(fixture().pairs[0].after.quality)){
    const f=fixture();f.pairs[0].after.quality[key]=false;
    assert.equal(net(f,true).reason,'quality_failed');
  }
  for (const stage of ['audit','implementation','validation']) {
    const f=fixture();delete f.overhead[stage];assert.equal(net(f,true).status,'withheld');
  }
  const f=fixture();f.overhead.validation.cost=1;
  assert.equal(net(f,true).status,'no_joint_saving');
  f.pairs[0].before.allAttempts=false;
  assert.equal(net(f,true).status,'withheld');
});
test('command line uses the strict evaluator and rejects misspelled flags',()=>{
  const run=(flag,doc)=>spawnSync(process.execPath,[resolve(__dirname,'../skills/prompt-audit/scripts/net.cjs'),flag],
    {encoding:'utf8',input:JSON.stringify(doc)});
  const f=fixture();delete f.pairs[0].after.conditions;delete f.pairs[0].before.conditions;
  assert.equal(JSON.parse(run('--instructions',f).stdout).status,'withheld');
  assert.notEqual(run('--instruction',f).status,0);
});
