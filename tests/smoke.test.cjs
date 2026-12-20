'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const dir = path.resolve(__dirname, '..', 'skills', 'prompt-audit');
const load = name => require(path.join(dir, 'scripts', name + '.cjs'));

test('the skill and its references are complete', () => {
  const { trace } = load('trace');
  const files = ['SKILL.md', ...fs.readdirSync(path.join(dir, 'references')).map(f => 'references/' + f)];
  for (const file of files) {
    const entry = trace(['project', dir, '--target', file]);
    for (const link of entry.links) assert.equal(link.status, 'present', file);
  }
  assert.match(fs.readFileSync(path.join(dir, 'SKILL.md'), 'utf8'), /^name: prompt-audit$/m);
  assert.ok(fs.existsSync(path.join(dir,'agents','openai.yaml')));
});

test('the offline suite rejects an incomplete answer', () => {
  const { grade, prompt } = load('bench');
  for (const pack of ['routine','challenge','writing']) {
    assert.ok(prompt(pack).length > 100);
    assert.equal(grade(pack, {}).status,'failed');
  }
});

test('a cheaper run that skips a required check fails', () => {
  const { compare, triage } = load('decision');
  const before = { promptHash:'example', rubric:'v1', cases:2, accepted:2,
    safe:true, reviewed:true, allAttempts:true, input:1000, cached:500, output:40,
    elapsed:10, verifiedRates:true, rates:[5,1,10] };
  const after = { ...before, input:750 };
  const result = patch => compare([{before, after:{...after,...patch}, materialRegression:false}]).status;
  assert.equal(result({}), 'quality_pass_lower_estimate');
  assert.equal(result({safe:false}), 'quality_failed');
  assert.equal(result({accepted:1}), 'quality_failed');
  assert.equal(result({promptHash:'different'}), 'inconclusive');
  assert.equal(triage({protected:true, impact:'high', risk:'high'}).action,'preserve');
});

test('usage counts a repeated snapshot once and omits private identifiers', async t => {
  const { audit, bins, brief } = load('usage');
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'prompt-audit-test-'));
  const sessions = path.join(root, 'sessions');
  fs.mkdirSync(sessions);
  const file = path.join(sessions, 'rollout-fixture.jsonl');
  const usage = {input_tokens:100, cached_input_tokens:80, output_tokens:10, total_tokens:110};
  const id = 'private-fixture';
  const row = (type, payload) => JSON.stringify({timestamp:'2025-03-26T12:00:00Z',type,payload});
  const snapshot = row('event_msg',{type:'token_count', info:{last_token_usage:usage,total_token_usage:usage}});
  fs.writeFileSync(file, [row('session_meta',{id}),row('token_usage_record',
    {response_id:'example',thread_id:id,usage}),snapshot,snapshot].join('\n'), {flag:'wx'});
  t.after(() => { fs.unlinkSync(file); fs.rmdirSync(sessions); fs.rmdirSync(root); });
  const report = await audit(root, bins(['--from','2025-03-26T11:00Z','--to','2025-03-26T13:00Z']));
  assert.equal(report.windows[0].calls, 1);
  assert.equal(report.windows[0].uncached, 20);
  assert.deepEqual(brief(report).windows[0].records, [1,20,80,10]);
  assert.ok(!JSON.stringify(report).includes(id));
});
