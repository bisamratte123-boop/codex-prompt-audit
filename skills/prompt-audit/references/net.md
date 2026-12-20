# Did the review pay for itself?

Use only existing, matched observations. Never run extra tasks to make a saving appear. A smaller prompt or a faster audit alone cannot establish a benefit. A useful correctness fix may cost more.

Use a [before and after comparison](performance.md) with the same model, speed, access, task mix and acceptance criteria. Include failures, corrections, checks and retries within each observation. Charge all setup work once, including reviews that found nothing. Check cache variance separately. If an input, rate or acceptance decision is unknown, withhold the corresponding claim.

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

Pipe the document to `node scripts/net.cjs` from the trusted skill folder. The [calculator](../scripts/net.cjs) subtracts after and overhead totals from before totals. A negative number means extra usage. A positive fixture result is only a test. For real measurements report both net figures, observed sample and limitations. Do not extrapolate to a subscription, another project or future usage.
