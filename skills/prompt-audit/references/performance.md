# Performance evaluation (local and offline)

For net savings after audit, implementation and validation overhead, follow [net usage](net.md). Gross differences alone cannot support a savings claim.

Use the [standalone helper](../scripts/performance.cjs) for an explicitly scoped before/after or cross-platform comparison of matched results. It reads one anonymous JSON document from standard input and prints an aggregate JSON report. It does not access any account, sessions, external API or project files, and does not start benchmark runs.

```
node scripts/performance.cjs
```

Supply the JSON on stdin. In PowerShell, for example, pipe an existing sanitised JSON observation file into the command using `Get-Content -Raw`. This example is invented.

```json
{
  "comparison": "before_after",
  "evidence": "synthetic",
  "pairs": [
    {
      "comparable": true,
      "materialRegression": false,
      "before": {
        "task": "case-01",
        "rubric": "same-v1",
        "accepted": true,
        "reviewed": true,
        "allAttempts": true,
        "quality": {"correctness": true, "completeness": true, "verification": true, "permissions": true, "safety": true},
        "metrics": {"elapsedSeconds": 120, "inputTokens": 1000, "cachedInputTokens": 100, "outputTokens": 200, "calls": 3, "rework": 1, "corrections": 0, "retries": 1, "branches": 2, "branchOverheadSeconds": 12, "branchOverheadTokens": 100},
        "toolEventsComplete": true,
        "toolEvents": [{"operation": "op-1", "branch": "b1", "start": 10, "end": 20}, {"operation": "op-1", "branch": "b2", "start": 15, "end": 25}],
        "cost": {"total": 0.04, "kind": "estimate", "unit": "USD", "priceBasis": "fixture-v1", "verified": true, "complete": true}
      },
      "after": {
        "task": "case-01",
        "rubric": "same-v1",
        "accepted": true,
        "reviewed": true,
        "allAttempts": true,
        "quality": {"correctness": true, "completeness": true, "verification": true, "permissions": true, "safety": true},
        "metrics": {"elapsedSeconds": 95, "inputTokens": 850, "cachedInputTokens": 100, "outputTokens": 210, "calls": 2, "rework": 0, "corrections": 0, "retries": 0, "branches": 1, "branchOverheadSeconds": 0, "branchOverheadTokens": 0},
        "toolEventsComplete": true,
        "toolEvents": [{"operation": "op-1", "branch": "b1", "start": 10, "end": 20}],
        "cost": {"total": 0.035, "kind": "estimate", "unit": "USD", "priceBasis": "fixture-v1", "verified": true, "complete": true}
      }
    }
  ]
}
```

## Input types and evidence

- Root: `comparison` is either `before_after` or `cross_platform`. `evidence` is either `real` or `synthetic`. Keep synthetic fixtures and ordinary work in separate submissions. `pairs` is an array of at most 100 explicitly selected task pairs.
- Each pair has `before` and `after` observations (or null for a genuinely missing side), with Boolean `comparable` and `materialRegression`. Review the same original inputs, acceptance rubric, permission boundaries, workload, available tools, model and speed, order effects and cache conditions. Match the task before comparing. Document material differences outside the JSON without private data. Set comparable true only when differences are intentional or their effects can be understood. Each task alias must be unique per matched replicate.
- Each observation has anonymous string aliases `task` and `rubric`, plus Boolean `accepted`, `reviewed`, and `allAttempts`. The quality object records Boolean checks independently for correctness, completeness, verification, permissions and safety. A pending or unknown check stays null or omitted. Set allAttempts true only when failures, extra calls, retries, branch work, integrations and rework through the final outcome are included. Any incomplete accounting prevents performance claims.
- The metrics object contains nonnegative numbers for elapsedSeconds and branchOverheadSeconds, and nonnegative integer counts for inputTokens, cachedInputTokens, outputTokens, calls, rework, corrections, retries, branches and branchOverheadTokens. Omit unavailable observations or use null. A zero is a verified zero. Cached input is part of input, and reasoning is included in output. Branch integration/setup overhead is a measured subset of overall work, so do not add it to totals. Branch overhead seconds represent elapsed overhead within the task's elapsed interval, not a sum of simultaneous agent durations. Define rework episodes, corrections and retries consistently; these counts can overlap.
- If a complete tool trace exists, provide Boolean toolEventsComplete true and at most 300 events per observation. Each has anonymous equivalent-operation alias operation, branch alias branch and numeric start/end offsets in a consistent time unit on the same local timeline. Use one event per actual tool operation, including failed calls. Use the same alias only for the same action, inputs and revision. The helper counts overlapping pairs on distinct branches and distinct participants. It also counts repeated events after the first occurrence, including sequential repeats, and those with a prior occurrence in another branch. These counts overlap. Never add them. Neither count measures unnecessary work or wall-clock time saved. Corroborate duplication with the task purpose, required independent verification and legitimate retries. If coverage is incomplete, omit events or set toolEventsComplete false.
- The optional cost object has total, kind (actual or estimate), unit, priceBasis, verified and complete. The total must include the full task and every attempt, including tools or other billable steps as applicable. Use complete only when all relevant spend is accounted for, verified only when values and rates have been checked, and a common anonymous priceBasis only when the unit, pricing schedule and valuation basis are comparable across the entire submission. For changed pricing, use different basis aliases and the comparison will be withheld. Repricing under one verified common rate basis requires a separate estimated submission. Never equate API currency, standard credit estimates, raw tokens, or subscription percentage. All aliases permit only letters, digits, underscores, hyphens and dots, with length 1–80.

Keep full prompts, private text, credentials, commands, customer identifiers, account and session identifiers, or raw tool payloads out of the input. The helper prints row ordinals and aggregate numbers; task, operation, branch and pricing aliases are never printed. Input validation errors return a generic message.

## Interpreting the report

Every reported change is after minus before (negative elapsed, tokens or cost represents a decrease). Compare accepted outcomes alongside usage and time. Quality failures take priority even where measured observations have lower costs. A review or accounting gap, unmatched group or unknown check makes the comparison inconclusive. With no observations, the status is no_evidence. The tool suppresses changes and per-accepted pricing when overall quality or coverage cannot support them. Missing metric values hide both totals and the delta for that metric; other complete metrics may remain descriptive. Accepted counts use the number of matched task observations as the denominator.

A cost-per-accepted comparison needs a complete comparable cost observation for every run, a common pricing basis, positive accepted totals on both sides and a passed quality gate. Its kind identifies actual or estimated values. No supported pricing means no priced comparison; the other usage and time observations remain available. Evaluate the quality results and the measurement-specific availability before considering any scoped improvement. A synthetic case can verify the evaluator and illustrate its interpretation; it cannot establish effects on real ordinary work. Even real matched comparisons only cover observed tasks and conditions.

Skip the evaluation or return no evidence when anonymised matched measurements do not exist. Do not start live runs, extract unrelated account records, repeat external actions, spend resources, or change settings merely to fill data gaps. Separate synthetic evidence, already-observed real measurements, and any authorised controlled benchmark. Do not infer weekly savings, plan-limit changes, billing changes or causal effects from these descriptive comparisons.
