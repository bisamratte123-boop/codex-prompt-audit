# Usage and quality

## Usage

Use the account usage tool once for current limits when available. Keep only used percent, window length and reset time. Use the relevant bucket and local timezone. A rate limit is account-wide. Never expose account identifiers or assume meters apply to one machine.

Only for an explicit request to analyse the user’s own local session history, after explaining the cross-project scope and excluding shared profiles, run the bundled Node helper from the skill folder. It has no dependencies, network or writes. Use the default trailing 24 hours or the requested interval. Timestamps require a zone. Start is inclusive and end exclusive.

```
node scripts/usage.cjs --brief
node scripts/usage.cjs --from <ISO-start> --to <ISO-end>
node scripts/usage.cjs --from <ISO-start> --split <ISO-change> --to <ISO-end>
```

Start with --brief before any date flags. Meter rows show used percent, minutes, reset epoch seconds and timestamp. Omit the flag for detailed counters only when needed. It aggregates Codex session and archive counters across the local account. Do not run it for a narrower project or chat scope. Use only scoped evidence then. If unavailable, say what is missing and avoid inferring savings. Never dump session files or load conversations to fill gaps.

- Report calls (distinct advancing usage snapshots), model and effort mix, cached and uncached input, output and peak input. Reasoning is a diagnostic subset, never add it again. Compare by origin, largest thread and linked group. A minute with several active threads suggests overlap, not necessarily waste. Inherited metadata may link branches. The format is observational and incomplete, especially across clients, copied history and version changes.
- Check coverage, invalid counts, mismatches, ambiguous tails and gaps between last local activity and live meter. Missing data is unknown. A reset, different bucket or changed window makes meter deltas unreliable. Allow small timestamp rounding. Avoid attributing a meter movement to one task or treating cached context as free. Exclude this audit where possible.
- Check saved defaults against observed usage. Prioritise repeated work and avoidable expensive calls. Keep required tests, research, escalation and independent review. Give one practical next step. Use [official rates](https://learn.chatgpt.com/docs/pricing) only after checking the model, date and speed. Standard credit equivalent per million = (uncached × input rate + cached × cached rate + output × output rate) / 1,000,000. Label estimates and excluded models. Never convert them directly into plan percentages or invoices.

## Attribution

The `pairing` field cross-checks record and snapshot counts by thread and identical input, cached input and output. Pre-compression records are accounted separately. Matching totals with mismatched individual records remain partial. Equal counts can coincide, so use this only as a consistency check. Recheck the same historical interval after an archive or client change. Earlier records that disappear must remain a coverage gap even when the remaining period balances.

Use `reconciliation` as a consistency check. Its residual is response records minus ordinary snapshots minus pre-compaction records, in order of count, total input including cache, cached input and output. Negative values mean more in the snapshot comparison. This differs from the uncached-input columns of the brief rows. A difference is unresolved until independently explained. Missing streams are unavailable. Partial means coverage or timing limits remain. Balanced means arithmetic agreement for observed counters only. None of these states establishes complete account coverage, causal attribution or billing. Avoid claiming exact savings when a comparison has unresolved gaps.

When a split falls mid-turn, delayedAcrossSplit in the later interval counts candidate snapshot matches with an earlier record in the same thread using identical input, cache, output and total. Report the delay and use one time basis consistently. Verify reconciliation across the combined interval. Never silently shift an event to improve a result.

Compare snapshot totals to activity.responseRecords independently. These are overlapping counters, never add them together. If their difference equals recordsBeforeCompaction across counts, inputs, cache and outputs with no invalid rows or disagreements, report ordinary calls and the separate compression records. Otherwise show both and label any gap. A missing record stream is unavailable, never zero cost. Use either consistent source for comparisons. The model breakdown is based on ordinary snapshots.

The activity table counts unique completed item IDs per interval including failures. For each tool, server, plugin or skill-read label it shows model responses immediately following that activity before a turn boundary. Several labels can share the same response, several events can precede one response, and a final event can have no observed next response. Never sum rows, assign exact charges, or infer causality. Types without matching events are unknown. Read-shaped commands mentioning a skill are weak evidence, not proof of invocation. Rare identifiers are grouped as other. Identical shell invocations are counted by fingerprint in memory. Polling, validation and retries may be justified. Flag waste only with corroboration. Avoid raw command or argument output.

## Verify

Use the actual change time and comparable before/after evidence. For logged work use the split option. For ephemeral runs use their returned counters separately. Do not run extra paid tasks, repeat live actions or change settings during an audit. Use the same task, relevant inputs, acceptance checks and permission boundaries on both sides. Account for model, speed, cache warmth, extra calls, failures, rework and elapsed time. Compare per completed and accepted task. Different workloads or missing evidence are inconclusive.

Include the audit itself, applying and validating any change, unsuccessful attempts and follow-up work in net comparisons. For a measured comparison use [net usage](net.md). Without these costs report only gross differences.

Check correctness, completeness, safety and required verification independently of spend. Report regressions first even if cheaper. Recommend escalating or reverting the affected task class if quality falls. Claim an improvement only for the measured scope when acceptance passes and comparable usage falls. Distinguish a small synthetic test, a constant-token price comparison, and evidence from ordinary work. Leave a concise comparison in chat with the dates, method, quality checks, limits and next check.

For comparable counters and a defined rubric use the [quality gate](benchmark.md). If a live benchmark is not authorised, rely on supplied or previously measured evidence. Show raw tokens alongside a priced estimate even where they move in opposite directions. Report failures and qualitative preferences separately.
