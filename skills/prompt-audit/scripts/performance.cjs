'use strict';

// All observations are supplied by the caller. No external records are read.
const units = {
  elapsedSeconds: 'seconds',
  inputTokens: 'tokens including cached input',
  cachedInputTokens: 'tokens',
  outputTokens: 'tokens including reasoning',
  calls: 'model calls',
  rework: 'rework episodes',
  corrections: 'corrections',
  retries: 'retries',
  toolCalls: 'tool events',
  repeatedEvents: 'events beyond first equivalent operation',
  crossBranchRepeatedEvents: 'repeated events with a preceding equivalent operation on another branch',
  serialCrossBranchRepeats: 'events following a completed equivalent operation on another branch',
  overlappingRepeatPairs: 'event pairs',
  overlappingRepeatEvents: 'distinct events',
  branches: 'branches',
  branchOverheadSeconds: 'seconds',
  branchOverheadTokens: 'tokens including cached input and output'
};
const checks = ['correctness', 'completeness', 'verification', 'permissions', 'safety'];
const counts = new Set(Object.keys(units).filter(key => !key.endsWith('Seconds')));
const known = value => value !== undefined && value !== null;
const flag = value => {
  if (known(value) && typeof value !== 'boolean') throw Error();
  return known(value) ? value : null;
};
function measure(value, integer = false) {
  if (!known(value)) return null;
  if (!Number.isFinite(value) || value < 0 || value > 1e12 || (integer && !Number.isSafeInteger(value))) throw Error();
  return value;
}
function id(value) {
  if (typeof value !== 'string' || !/^[A-Za-z0-9_.-]{1,80}$/.test(value)) throw Error();
  return value;
}
function toolMetrics(events, complete) {
  if (flag(complete) !== true) return {};
  if (!Array.isArray(events) || events.length > 300) throw Error();
  const participants = new Set();
  let overlappingRepeatPairs = 0;
  for (const [i, event] of events.entries()) {
    id(event.operation);
    id(event.branch);
    const start = measure(event.start), end = measure(event.end);
    if (start === null || end === null || start > end) throw Error();
    for (let j = 0; j < i; j++) {
      const other = events[j];
      if (event.operation === other.operation && event.branch !== other.branch &&
          Math.max(start, other.start) < Math.min(end, other.end)) {
        overlappingRepeatPairs++;
        participants.add(i);
        participants.add(j);
      }
    }
  }
  // An overlap-only test misses the common case where a lead repeats a
  // specialist's lookup after receiving the handoff. Count events once per
  // measure. A repeated event can be legitimate (for example a safety gate).
  const seen = new Map();
  let repeatedEvents = 0, crossBranchRepeatedEvents = 0, serialCrossBranchRepeats = 0;
  for (const {operation, branch, start, end} of [...events].sort((a,b) => a.start-b.start || a.end-b.end)) {
    const earlier = seen.get(operation) || [];
    if (earlier.length) repeatedEvents++;
    if (earlier.some(prior => prior.branch !== branch)) crossBranchRepeatedEvents++;
    if (earlier.some(prior => prior.branch !== branch && prior.end <= start)) serialCrossBranchRepeats++;
    earlier.push({branch, end});
    seen.set(operation, earlier);
  }
  return {toolCalls: events.length, repeatedEvents, crossBranchRepeatedEvents, serialCrossBranchRepeats,
    overlappingRepeatPairs, overlappingRepeatEvents: participants.size};
}
function side(data) {
  if (!data || typeof data !== 'object') throw Error();
  const metrics = {};
  const toolValues = toolMetrics(data.toolEvents, data.toolEventsComplete);
  for (const key of Object.keys(units)) {
    metrics[key] = measure(key in toolValues ? toolValues[key] : data.metrics?.[key], counts.has(key));
  }
  for (const key of ['toolCalls','repeatedEvents','crossBranchRepeatedEvents','serialCrossBranchRepeats',
    'overlappingRepeatPairs','overlappingRepeatEvents']) {
    metrics[key] = toolValues[key] ?? null;
  }
  if (metrics.cachedInputTokens > metrics.inputTokens && metrics.inputTokens !== null && metrics.cachedInputTokens !== null) throw Error();
  if (metrics.branchOverheadTokens !== null &&
      metrics.inputTokens !== null && metrics.outputTokens !== null &&
      metrics.branchOverheadTokens > metrics.inputTokens + metrics.outputTokens) throw Error();
  if (metrics.branchOverheadSeconds !== null && metrics.elapsedSeconds !== null &&
      metrics.branchOverheadSeconds > metrics.elapsedSeconds) throw Error();
  metrics.totalTokens = metrics.inputTokens === null || metrics.outputTokens === null ? null : metrics.inputTokens + metrics.outputTokens;
  let cost = null;
  if (data.cost != null) {
    const item = data.cost;
    const total = measure(item.total);
    if (flag(item.verified) === true && flag(item.complete) === true && total !== null) {
      if (!['actual', 'estimate'].includes(item.kind)) throw Error();
      cost = {total, kind: item.kind, unit: id(item.unit), priceBasis: id(item.priceBasis)};
    }
  }
  return {task: id(data.task), rubric: id(data.rubric), accepted: flag(data.accepted),
    reviewed: flag(data.reviewed), allAttempts: flag(data.allAttempts),
    checks: checks.map(check => flag(data.quality?.[check])), metrics, cost};
}
function evaluate(data) {
  if (!data || !['before_after', 'cross_platform'].includes(data.comparison) ||
      !['real', 'synthetic'].includes(data.evidence) ||
      !Array.isArray(data.pairs) || data.pairs.length > 100) throw Error();
  const rows = [], matched = [], seen = new Set();
  for (const pair of data.pairs) {
    const before = pair.before == null ? null : side(pair.before);
    const after = pair.after == null ? null : side(pair.after);
    const comparable = flag(pair.comparable);
    const materialRegression = flag(pair.materialRegression);
    if (!before || !after || before.task !== after.task || before.rubric !== after.rubric ||
        comparable !== true || seen.has(before.task)) {
      const observedFailure = materialRegression === true || (after !== null && (after.accepted === false || after.checks.includes(false)));
      rows.push({pair: rows.length + 1, status: observedFailure ? 'quality_failed' : 'unpaired_or_incomparable'});
      continue;
    }
    seen.add(before.task);
    const regression = materialRegression === true || after.accepted === false || after.checks.includes(false);
    const missing = before.accepted === null || after.accepted === null || materialRegression === null ||
      before.reviewed !== true || after.reviewed !== true || before.allAttempts !== true || after.allAttempts !== true ||
      before.checks.includes(null) || before.checks.slice(-2).includes(false) ||
      (before.accepted===true && before.checks.includes(false)) || after.checks.includes(null);
    const status = regression ? 'quality_failed' : missing ? 'inconclusive' : 'quality_passed';
    matched.push({before, after, status});
    rows.push({pair: rows.length + 1, status});
  }

  const status = data.pairs.length === 0 ? 'no_evidence'
    : rows.some(row => row.status === 'quality_failed') ? 'quality_failed'
    : rows.some(row => row.status !== 'quality_passed') ? 'inconclusive'
    : 'quality_passed';
  const covered = matched.length > 0 && matched.length === rows.length;
  const comparisonsAllowed = status === 'quality_passed' && covered;
  const aggregate = getter => {
    const left = matched.map(pair => getter(pair.before));
    const right = matched.map(pair => getter(pair.after));
    if (!covered || left.includes(null) || right.includes(null)) return {before: null, after: null, change: null, status: 'missing_or_unpaired'};
    const sum = list => list.reduce((total, value) => total + value, 0);
    const before = sum(left), after = sum(right);
    return {before, after, change: comparisonsAllowed ? after - before : null,
      status: comparisonsAllowed ? 'measured' : 'comparison_withheld'};
  };
  const metrics = {};
  for (const [key, unit] of Object.entries({...units, totalTokens: 'tokens including cached input and output'})) {
    metrics[key] = {unit, ...aggregate(result => result.metrics[key])};
  }
  const accepted = aggregate(result => result.accepted === null ? null : Number(result.accepted));
  const cost = {status: 'missing_or_unpaired', unit: null, kind: null, before: null, after: null, change: null};
  const prices = matched.flatMap(pair => [pair.before.cost, pair.after.cost]);
  if (covered && prices.every(Boolean)) {
    const first = prices[0];
    if (!prices.every(price => price.unit === first.unit && price.kind === first.kind && price.priceBasis === first.priceBasis)) {
      cost.status = 'changing_or_incomparable_pricing';
    } else if (!comparisonsAllowed || !accepted.before || !accepted.after) {
      cost.status = 'comparison_withheld';
    } else {
      const totals = aggregate(result => result.cost.total);
      cost.before = totals.before / accepted.before;
      cost.after = totals.after / accepted.after;
      cost.change = cost.after - cost.before;
      cost.kind = first.kind;
      cost.unit = first.unit;
      cost.status = 'measured_per_accepted';
    }
  }
  return {comparison: data.comparison, evidence: data.evidence, status,
    pairs: rows.length, matchedPairs: matched.length, rows, accepted, metrics, costPerAccepted: cost};
}
module.exports = {evaluate};
if (require.main === module) {
  try {
    const raw = require('node:fs').readFileSync(0, 'utf8').replace(/^\uFEFF/, '');
    if (raw.length > 262144) throw Error();
    console.log(JSON.stringify(evaluate(JSON.parse(raw))));
  } catch {
    console.error('Invalid performance input. Supply anonymous matched measurements on stdin.');
    process.exitCode = 1;
  }
}

