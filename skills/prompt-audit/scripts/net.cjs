'use strict';

// All inputs are aggregate or anonymous measurements supplied on stdin.
const {evaluate} = require('./performance.cjs');
const valid = n => Number.isSafeInteger(n) && n >= 0 && n <= 1e12;
const amount = n => Number.isFinite(n) && n >= 0 && n <= 1e12;
const conditions = ['model','effort','speed','access','environment','inputRevision'];
function sameContext({before, after}) {
  return conditions.every(k => {
    const a = before.conditions?.[k], b = after.conditions?.[k];
    return typeof a === 'string' && /^[A-Za-z0-9_.-]{1,80}$/.test(a) && a === b;
  });
}
function net(data, strict = false) {
  const r = evaluate(data);
  const hold = reason => ({status: 'withheld', reason, evidence: r.evidence, pairs: r.pairs});
  if (r.comparison !== 'before_after' || r.status !== 'quality_passed') return hold(r.status === 'quality_passed' ? 'wrong_comparison' : r.status);
  if (r.accepted.before !== r.pairs || r.accepted.after !== r.pairs) return hold('unequal_or_incomplete_acceptance');
  const specified = data.pairs.some(p => p.before.conditions != null || p.after.conditions != null);
  if ((strict || specified) && !data.pairs.every(sameContext)) return hold('missing_or_changed_conditions');
  if (strict && data.pairs.some(p => p.instructionsOnly !== true)) return hold('multiple_changes_or_unknown');
  const m = r.metrics;
  if (m.totalTokens.status !== 'measured' || m.cachedInputTokens.status !== 'measured') return hold('missing_counters');
  const {overhead} = data;
  if (overhead?.complete !== true || overhead.distinct !== true ||
      overhead.sameConditions !== true) return hold('unverified_overhead_or_conditions');
  const extra = [overhead.audit, overhead.implementation, overhead.validation];
  if (!extra.every(x => valid(x?.tokens)) || extra[0].tokens === 0) return hold('missing_overhead');
  const compare = (before, after, setup) => {
    const gross = before - after;
    const delta = gross - setup;
    return {before, after, overhead: setup, netSaved: delta, grossSaved: gross};
  };
  const tokens = compare(m.totalTokens.before, m.totalTokens.after, extra.reduce((n,x)=>n+x.tokens,0));
  const result = {status:'tokens_only', evidence:r.evidence, pairs:r.pairs, tokens, cost:null};
  if (strict) {
    result.cacheShare = {};
    for (const side of ['before','after']) {
      result.cacheShare[side] = m.inputTokens[side] ? m.cachedInputTokens[side] / m.inputTokens[side] : null;
    }
    result.observed = {};
    for (const key of ['branches','toolCalls','repeatedEvents','crossBranchRepeatedEvents',
      'serialCrossBranchRepeats','overlappingRepeatEvents','calls','retries','rework','elapsedSeconds']) {
      result.observed[key] = m[key].status === 'measured'
        ? {before:m[key].before, after:m[key].after} : null;
    }
  }
  if (r.costPerAccepted.status !== 'measured_per_accepted') return result;
  const first = data.pairs[0].before.cost;
  if (overhead.unit !== first.unit || overhead.priceBasis !== first.priceBasis || overhead.kind !== first.kind ||
      !extra.every(x => amount(x.cost)) || extra[0].cost === 0) return result;
  const sum = key => data.pairs.reduce((n,x) => n+x[key].cost.total,0);
  const cost = compare(sum('before'),sum('after'),extra.reduce((n,x)=>n+x.cost,0));
  result.cost = {unit:first.unit,kind:first.kind,...cost};
  // Avoid treating floating-point noise at break-even as a gain.
  const tolerance = Number.EPSILON * Math.max(1,cost.before,cost.after,cost.overhead) * (r.pairs + 4);
  const win = tokens.netSaved > 0 && cost.netSaved > tolerance;
  result.status = !win ? 'no_joint_saving' : r.evidence === 'real' ? 'positive_observed_sample' : 'positive_fixture_only';
  return result;
}
module.exports = {net};
if (require.main === module) {
  try {
    const raw = require('node:fs').readFileSync(0,'utf8').replace(/^\uFEFF/,'');
    if (raw.length > 262144) throw Error();
    const args = process.argv.slice(2);
    if (args.length > 1 || (args.length && args[0] !== '--instructions')) throw Error();
    console.log(JSON.stringify(net(JSON.parse(raw), args.length === 1)));
  } catch {
    console.error('Invalid net comparison. Supply anonymous matched observations with separate overhead.');
    process.exitCode = 1;
  }
}
