# History, dependents and evidence

## Trace only the proposed change

Run the [trace helper](../scripts/trace.cjs) only on a relevant target. Examples from the installed skill directory

```
node scripts/trace.cjs global --target AGENTS.md --line 20 --history
node scripts/trace.cjs project <absolute-project-root> --target .agents/skills/example/SKILL.md --name example --line 8 --history
```

Use a verified root, relative target, optional public symbol and nonblank line. Add `--prior <approved-snapshot-of-same-filename>` when available. Never discover or open unrelated archives. Only use history in a trusted, ordinary repository with a trusted current Git executable. It samples the last six revisions of that file by reading blobs without checkouts, hooks or text conversion. Unsupported repositories, renames, uncommitted changes and missing evidence limit inference. Without history use authorised change records or an explicit prior. Exact line matches and unique trimmed line counts describe text only.

Identify the triggering incident, affected version, user decision and failure the instruction aimed to prevent. Cite a revision, snapshot or approved decision when available. Separate verified purpose from inference. If unavailable, label unknown. A rule can have a current purpose even if its original workaround is obsolete. Keep safety constraints and established business procedures. Test the disputed behaviour on a harmless fixture before removing a mitigation.

## Look in both directions

- Check every reference from the proposed edit and every caller of its symbol, path and relevant aliases. Inspect only the necessary context. The helper returns candidate locations and direct Markdown link status. Validate each hit manually. A match in a sample, quoted history or a shadowed file is not an active dependency.
- Bounded local scan of common source and instruction formats. Limits are 700 checked files, 8 MiB, 256 KiB per file, 12,000 directory entries and 25 matched files. Links, vendor folders and sensitive locations are skipped. The global scan covers Codex home user guidance, skills, agents, prompts, hooks and counts of matching local automation definitions. Check separate user skill roots within scope. Never reveal automation contents or project data. Skip the helper for narrower targets where even a bounded scan would exceed scope.
- Check indirect references through manifests, task runners, tests, CI, skill metadata, defaults, nested overrides and conditional branches. Dynamic consumers, other machines, remote schedules, unverified aliases and outside-scope references stay unknown. Never run audited commands. If a caller still needs the behaviour, retain it or propose a migration and a regression test for each affected path.

## Score each finding

Use the following scale or pass an array of evidence objects via stdin to `node scripts/decision.cjs triage`. See [decision helper](../scripts/decision.cjs).

- Impact is high for lost work, material recurring costs or correctness failures, medium for bounded rework and low for minor friction. A verified authorisation or safety breach is P0. Other high, medium and low impacts are P1, P2 and P3.
- Confidence is high for directly observed and independently reproduced evidence, medium for a supported observation and low for unresolved inference. Score change risk separately by reversibility, affected consumers and permission sensitivity.
- Input fields are impact, risk (high/medium/low), and boolean observed, reproduced, supported, protected, boundaryViolation, historyChecked, dependentsChecked, unresolved. Unknown evidence does not count as checked. Protected constraints stay. High-risk, uncertain and unresolved changes require review. Medium risk or confidence calls for a test. Only confirmed low-risk improvements with resolved dependencies qualify for a patch proposal.
- Give location and evidence, scope, likely consequence, alternatives, verification and rollback. Show a minimal exact before/after patch for eligible changes without private text. Omit unresolved changes from that patch. Never apply during review. For a clean audit report the coverage and its limits.
