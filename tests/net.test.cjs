'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const {net} = require('../skills/prompt-audit/scripts/net.cjs');
function example() {
  const price = {priceBasis:'rate1',kind:'estimate',unit:'credit'};
  const side = (tokens,cost) => ({
    accepted:true,reviewed:true,allAttempts:true,task:'example',rubric:'ok',
    quality:{correctness:true,completeness:true,verification:true,permissions:true,safety:true},
    metrics:{inputTokens:tokens,cachedInputTokens:50,outputTokens:100},
    cost:{...price,total:cost,verified:true,complete:true}
  });
  return {comparison:'before_after', evidence:'synthetic',
    pairs:[{comparable:true,materialRegression:false,before:side(1000,1),after:side(200,0.4)}],
    overhead:{...price,complete:true,distinct:true,sameConditions:true,
      audit:{tokens:300,cost:0.25},implementation:{tokens:40,cost:0.05},validation:{tokens:60,cost:0.1}}};
}
test('subtracts overhead once and separates simulations from real samples',()=>{
  const x=example();const y=net(x);
  assert.equal(y.status,'positive_fixture_only');
  assert.equal(y.tokens.netSaved,400);
  assert.ok(Math.abs(y.cost.netSaved-0.2)<1e-9);
  x.evidence='real';
  x.pairs.push(structuredClone(x.pairs[0]));
  x.pairs[1].before.task=x.pairs[1].after.task='second';
  assert.equal(net(x).status,'positive_observed_sample');
  assert.equal(net(x).tokens.netSaved,1200);
});
test('rejects a nominal saving lost to review or validation cost',()=>{
  const x=example();
  x.overhead.validation.cost=0.3;
  assert.equal(net(x).status,'no_joint_saving');
  x.overhead.validation.cost=0;
  x.overhead.implementation.tokens=500;
  assert.equal(net(x).status,'no_joint_saving');
  assert.equal(net(x).tokens.netSaved,-60);
});
test('no credit comparison without rates and cache evidence',()=>{
  const x=example();
  x.overhead.priceBasis='different';
  assert.equal(net(x).status,'tokens_only');
  delete x.pairs[0].before.metrics.cachedInputTokens;
  assert.equal(net(x).status,'withheld');
});
test('withhold for missing, failed, unsafe or double-counted work',()=>{
  for(const mutate of [x=>delete x.overhead, x=>delete x.overhead.validation, x=>x.overhead.distinct=false,
    x=>x.overhead.sameConditions=false, x=>x.overhead.audit.tokens=-1, x=>x.overhead.audit.tokens=0,
    x=>x.pairs[0].before.accepted=false, x=>x.pairs[0].after.quality.safety=false,
    x=>x.pairs[0].after.allAttempts=false, x=>x.pairs[0].comparable=false,
    x=>x.pairs.push(x.pairs[0]), x=>x.pairs=[]]){
    const x=example();mutate(x);assert.equal(net(x).status,'withheld');
  }
});
