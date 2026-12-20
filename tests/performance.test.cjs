'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const {evaluate} = require('../skills/prompt-audit/scripts/performance.cjs');

const quality = {correctness: true, completeness: true, verification: true, permissions: true, safety: true};
const makeSide = (metrics = {}) => ({
  task: 'fixture-a', rubric: 'v1', accepted: true, reviewed: true, allAttempts: true,
  quality: {...quality},
  metrics: {elapsedSeconds: 100, inputTokens: 600, cachedInputTokens: 200, outputTokens: 100, calls: 2, rework: 1, corrections: 1, retries: 0,
    branches: 2, branchOverheadSeconds: 10, branchOverheadTokens: 100, ...metrics},
  cost: {total: 0.04, kind: 'estimate', unit: 'USD', priceBasis: 'same-rates', verified: true, complete: true}
});
const fixture = () => ({comparison: 'before_after', evidence: 'synthetic', pairs: [{
  comparable: true, materialRegression: false,
  before: makeSide(),
  after: makeSide({elapsedSeconds: 90, inputTokens: 500, outputTokens: 90, retries: 1})
}]});

test('reports matched totals, independent measures and gated cost per accepted', () => {
  const input = fixture();
  input.pairs[0].after.cost.total = 0.03;
  const result = evaluate(input);
  assert.equal(result.evidence, 'synthetic');
  assert.equal(result.status, 'quality_passed');
  assert.equal(result.metrics.elapsedSeconds.change, -10);
  assert.equal(result.metrics.totalTokens.change, -110);
  assert.equal(result.metrics.cachedInputTokens.change, 0);
  assert.equal(result.metrics.retries.change, 1);
  assert.equal(result.metrics.branchOverheadTokens.before, 100);
  assert.equal(result.costPerAccepted.before, 0.04);
  assert.equal(result.costPerAccepted.after, 0.03);
  assert.equal(result.accepted.after, 1);
});

test('no evidence and unpaired group withhold scope totals', () => {
  const input = fixture();
  input.pairs.length = 0;
  assert.equal(evaluate(input).status, 'no_evidence');
  const missing = fixture();
  missing.pairs.push({...missing.pairs[0], after: null});
  const result = evaluate(missing);
  assert.equal(result.status, 'inconclusive');
  assert.equal(result.matchedPairs, 1);
  assert.equal(result.metrics.totalTokens.before, null);
  assert.equal(result.costPerAccepted.status, 'missing_or_unpaired');
});

test('missing review and accounting cannot imply savings', () => {
  for (const field of ['reviewed', 'allAttempts']) {
    const input = fixture();
    input.pairs[0].after[field] = false;
    const result = evaluate(input);
    assert.equal(result.status, 'inconclusive');
    assert.equal(result.metrics.totalTokens.change, null);
    assert.equal(result.costPerAccepted.change, null);
  }
});

test('quality failure supersedes lower usage even with unknown review', () => {
  const input = fixture();
  input.pairs[0].after.quality.permissions = false;
  input.pairs[0].after.reviewed = null;
  assert.equal(evaluate(input).status, 'quality_failed');
  assert.equal(evaluate(input).metrics.elapsedSeconds.change, null);
});

test('missing measures and changing rates cannot support metric claims', () => {
  const input = fixture();
  delete input.pairs[0].before.metrics.elapsedSeconds;
  input.pairs[0].after.cost.priceBasis = 'new-price';
  const result = evaluate(input);
  assert.equal(result.metrics.elapsedSeconds.status, 'missing_or_unpaired');
  assert.equal(result.metrics.elapsedSeconds.change, null);
  assert.equal(result.costPerAccepted.status, 'changing_or_incomparable_pricing');
  assert.equal(result.metrics.totalTokens.change, -110);
  input.pairs[0].after.cost.complete = false;
  assert.equal(evaluate(input).costPerAccepted.status, 'missing_or_unpaired');
});

test('counts overlaps once per distinct pair, with unique participant count', () => {
  const input = fixture();
  const before = input.pairs[0].before;
  before.toolEventsComplete = true;
  before.toolEvents = [
    {operation: 'read', branch: 'a', start: 0, end: 10},
    {operation: 'read', branch: 'b', start: 1, end: 3},
    {operation: 'read', branch: 'c', start: 2, end: 4},
    {operation: 'read', branch: 'a', start: 10, end: 11},
    {operation: 'check', branch: 'c', start: 2, end: 4}
  ];
  input.pairs[0].after.toolEventsComplete = true;
  input.pairs[0].after.toolEvents = [];
  const result = evaluate(input);
  assert.equal(result.metrics.overlappingRepeatPairs.before, 3);
  assert.equal(result.metrics.overlappingRepeatEvents.before, 3);
  assert.equal(result.metrics.toolCalls.before, 5);
  before.toolEventsComplete = false;
  assert.equal(evaluate(input).metrics.toolCalls.before, null);
});

test('zero accepted baseline and impossible measurements suppress or reject', () => {
  const input = fixture();
  input.pairs[0].before.accepted = false;
  assert.equal(evaluate(input).costPerAccepted.status, 'comparison_withheld');
  input.pairs[0].before.metrics.cachedInputTokens = 999;
  assert.throws(() => evaluate(input));
});

test('an inconsistent accepted baseline cannot earn a savings verdict',()=>{
  const input=fixture();
  input.pairs[0].before.quality.correctness=false;
  assert.equal(evaluate(input).status,'inconclusive');
  assert.equal(evaluate(input).costPerAccepted.change,null);
});

test('cost counts every attempt across real matched results and does not expose aliases', () => {
  const input = fixture();
  input.evidence = 'real';
  input.comparison = 'cross_platform';
  const second = fixture().pairs[0];
  second.before.task = second.after.task = 'fixture-b';
  second.before.accepted = false;
  input.pairs.push(second);
  const result = evaluate(input);
  assert.equal(result.costPerAccepted.before, 0.08);
  assert.equal(result.costPerAccepted.after, 0.04);
  assert.equal(result.accepted.before, 1);
  assert.equal(result.accepted.after, 2);
  assert.equal(JSON.stringify(result).includes('fixture-'), false);
});

test('known candidate quality failure remains visible even if a pair is incomparable', () => {
  const input = fixture();
  input.pairs[0].comparable = false;
  input.pairs[0].after.quality.safety = false;
  const result = evaluate(input);
  assert.equal(result.status, 'quality_failed');
  assert.equal(result.matchedPairs, 0);
  assert.equal(result.metrics.totalTokens.change, null);
});
