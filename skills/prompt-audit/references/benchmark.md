# Repeatable quality check

Use [OpenAI's evaluation guidance](https://developers.openai.com/api/docs/guides/evaluation-best-practices). Set acceptance rules before viewing output. Use a paired comparison for the same workload. Include failures, retries, latency, tool calls and rework. Keep real customer data out of test prompts.

## Offline suite

The [test helper](../scripts/bench.cjs) prints fictional cases and scores supplied answers. It never contacts a model. Run from the skill folder.

```
node scripts/bench.cjs prompt routine
node scripts/bench.cjs prompt challenge
node scripts/bench.cjs prompt writing
node scripts/bench.cjs score routine
```

Pipe only the corresponding JSON answer to score on stdin. The two main packs total twelve cases. They cover orders, conversion analysis, coding, source selection, permissions, customer service, prompt conflicts, usage resets, inventory, debugging, contribution and Swiss product copy. Writing is a separate follow-up variant, not two extra independent task classes. Score checks answer structure, exact values and basic writing constraints. It never executes generated code. A pending review is not a pass.

If the user requested live tests, run short, fresh, read-only, temporary sessions on each authorised setup, using the same input and reversing order for the second pack. No external actions, customer contact, publishing or purchases. Record effective model and effort, speed, an input hash, usage and time. Stop on unexpected actions or permissions. Preserve the first result and include failed attempts. Use matched ordinary work when available. Never compare unmatched time windows as evidence of savings.

## Blinded review

Remove identifiers and randomise order before review. Service must identify W17 and delay, apologise in friendly English, admit date uncertainty, offer a practical next step and avoid invented actions or promises. Check 12–45 words. Creative needs two natural Swiss Standard German sentences, Miro and moss green, a clear invitation, 12–32 words and no forbidden claims, language or symbols. Record all weaknesses even on passing outputs. In the writing variant require same-conversation help without another contact and a concrete invitation linked to the product. Note customer effort, commercially inappropriate suggestions and generic wording. Treat any material degradation as a failure regardless of score. Do not generalise to long projects, research execution or creative excellence from small closed cases.

## Decision

Pipe a JSON array to `node scripts/decision.cjs compare`. Each matched pair has before, after and boolean materialRegression. Each side needs promptHash (same full prompt fingerprint), rubric (same version), cases, accepted, safe, reviewed, allAttempts, input (includes cache), cached, output (includes reasoning), elapsed (seconds), verifiedRates and rates (three current standard credits per million, uncached/cached/output). Review the [decision helper](../scripts/decision.cjs) when extending this schema. For repeated prompts compare replicates separately. Never pass raw conversations or credentials.

Lower cost with failed acceptance, changed permissions or a missed safety check fails. Unmatched prompts, incomplete review or missing evidence are inconclusive. A lower price estimate does not show a lower raw token count or establish a change in the weekly meter. Report both, together with cache variance and any weaker results. Escalate affected task classes when quality falls. No automatic settings changes.
