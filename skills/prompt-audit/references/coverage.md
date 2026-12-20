# Evidence and coverage

Run `python -I -B scripts/review.py plan <mode>` from a trusted installation for the exact criteria. Send one anonymous JSON object to `python -I -B scripts/review.py check <mode>` on stdin. The [review helper](../scripts/review.py) uses the original [mode definitions](../scripts/coverage.py). The v0.2 check command remains available for legacy count-only inputs. Never infer content review from a v0.2 inventory.

The workload plan preserves the earlier cross-platform efficiency coverage. The efficiency plan now lists only local instruction layers. An inventory cannot establish behaviour. Neither plan authorises collecting data.

## Recording a review

Use UTC at second precision, real observation time and one consistent unit per question. Collect one row per applicable area. For example, this fictional review covered all projects, a planned sample of their instructions and a blocked grants check. All omitted areas remain partial.

```json
{"asOf":"2026-01-01T10:00:00Z","kind":"fixture","records":{
 "chatProjects":{"source":"tool","done":8,"total":8,"checks":["enumerated","deduplicated","memoryMode"]},
 "projectRules":{"source":"ui","done":4,"total":8,"checks":["fieldsRead","meaningCompared","overrides"],"sample":{"method":"stratified","prior":true,"strata":2,"covered":2,"reviewed":true}},
 "grants":{"reason":"permission"}
}}
```

Use live for direct observations and fixture for simulations. Keep them separate. Sources are tool, ui, file, counter and provided. A supplied snapshot alone cannot verify current account state. Use the principal source and describe corroboration briefly. The script rejects unknown keys, invalid counts, mismatched project totals and out-of-scope evidence. Project sources and rules count inspected projects including confirmed empty panels. Nested rules count roots. Never pass names, raw text, URLs, logs, account data, IDs or credentials.

Only list criteria actually checked across the declared units. Use the intersection for uneven detail and describe exceptions. Set total to null if the denominator is unknown. Optional issues is a count of distinct findings against the area. A checked control can have a problem. An unknown control is never a successful test. The helper validates consistency, not truth. Verify observations against the owning sources. The status of every item must be defensible.

| Status | Evidence required |
|---|---|
| verified | All criteria, all declared units and necessary inventories checked. An authoritative zero can be recorded with absence complete_empty, source, done 0 and total 0. |
| sampled | Predefined eligible population and selection, at least two reviewed examples, full rubric, all intended strata represented and limits disclosed. Never imply population-wide certainty. |
| partial | Some criteria are missing, unknown denominator, incomplete collection, a convenience sample, unverified source or unresolved dependency. |
| awaiting | A run, acceptance, comparable task or measurement has yet to be observed. |
| blocked | A concrete permission, client, access or history limitation remains after a safe fallback. |
| not_applicable | Direct evidence establishes non-applicability. Use absence inapplicable or retired_confirmed for a confirmed retired GPT, with direct source and zero counts. Missing menus never suffice. |

For samples, declare the population, decision to be tested, selection method and quality criteria **before** looking at results. Choose random, systematic, stratified or paired. Include failures and hard cases. For a single stratum use strata and covered equal to 1. The reviewed flag means the planned review was completed. A tiny or biased sample may still be inadequate. Label it sample_only. Limit any inference to the population and period tested. Explicitly matched work can be assessed without inspecting all historical chats. Quality and cost remain separate.

Use a fixed reason when a check cannot finish. Blockers are no_access, unsupported, permission, unavailable_client, retired_unconfirmed and unavailable_history. Awaiting reasons are no_pair, not_yet_run, no_acceptance, missing_measurement, unreconciled, missing_snapshot and no_delivery_record. Partial reasons are sample_only, limited_scope, missing_detail, conflict, scan_limit, stale and incomplete_list. State the concrete reason and next evidence in the final report. An interrupted review must not be described as complete. Never report a single health percentage.

## Manual fallback

If Python is unavailable, follow the same decision rules using SPEC and DEPEND in the trusted review helper. Report the manual fallback. If a scripted test, save or comparison was requested, disclose that it did not run. No custom shell fallback may weaken validation. Include any additional material feature outside the 37 questions in the narrative.
