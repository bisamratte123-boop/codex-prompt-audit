# Did the review pay for itself?

For an explicitly authorised counter review, follow [usage](usage.md) within its limits. Otherwise use only supplied, anonymous matched observations. Never fetch history to fill in missing values. Never run extra tasks to make a saving appear. A smaller prompt or a faster audit alone cannot establish a benefit. A useful correctness fix may cost more.

Use a [before and after comparison](performance.md) with the same model, speed, access, task mix and acceptance criteria. Include failures, corrections, checks and retries within each observation. Charge all setup work once, including reviews that found nothing. Check cache variance separately. If an input, rate or acceptance decision is unknown, withhold the corresponding claim.

## Isolate the effect of an instruction change

Use `node scripts/net.cjs --instructions` for this question. Keep routing and model experiments separate. Freeze the tasks, inputs, expected checks and failure rules before comparing. Include routine tasks and boundary cases such as changed facts, missing permission and required independent review. Record wrong answers, omitted required calls and unexpected operations. Do not retest a loss until it disappears.

In each pair set `instructionsOnly` to true only if the instructions were the sole planned intervention. Add an anonymous conditions object to both before and after, for example

```json
{"conditions":{"model":"m1","effort":"e1","speed":"s1","access":"a1","environment":"env1","inputRevision":"v1"}}
```

Aliases must stand for observed conditions, including model routes used by any agents. Use the same alias only for equivalent evidence. Missing, changed or unverified conditions preclude attribution. Compare cache shares and reprice the two sides at equal cache share when that could change the conclusion. Sequence repeats include legitimate checks. Distinguish changed inputs, independent assurance and retries before classifying a repeat as waste. Do not sum overlapping measures. A lower cost per accepted task with more tokens is a mixed result.

## Include adoption costs

Add this illustrative top-level field to the comparison document. Each entry contains total tokens including cache and output, and optionally cost on the same basis as the pairs.

```json
{
  "overhead": {
    "complete": true, "distinct": true, "sameConditions": true,
    "unit": "credits", "kind": "estimate", "priceBasis": "fixed-v1",
    "audit": {"tokens": 7000, "cost": 0.29},
    "implementation": {"tokens": 0, "cost": 0},
    "validation": {"tokens": 2000, "cost": 0.12}
  }
}
```

Set complete only when all costs are included, distinct only when no cost overlaps the pairs or other entries, and sameConditions only after checking comparability. Use zero for verified zero model use, such as a manual edit. Separately disclose human effort and any unmeasured costs. Use synthetic for simulations, including controlled tests on public examples.

Pipe the document to the [calculator](../scripts/net.cjs) from the trusted skill folder. Use the strict flag above for instruction edits. The original `node scripts/net.cjs` command remains available for descriptive comparisons without attribution. A negative saving means extra usage. A positive fixture result is only a test. For real measurements report both net figures, observed sample and limitations. Do not extrapolate to a subscription, another project or future usage. If setup is incomplete, use the performance helper only for gross measurements and withhold net savings.
