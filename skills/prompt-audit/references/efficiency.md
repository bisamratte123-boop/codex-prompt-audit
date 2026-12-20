# Instruction efficiency

Find the smallest rule change that avoids real work while preserving the result. Use this for local instruction checks, including when doing a full or global audit. Reuse evidence already in context. Do not start agents, open session history or account data, run projects, or request additional workloads. No baseline or helper is required.

## Establish the active layers

Use the named scope only. A file or project restriction excludes personal settings. Global excludes projects. Without a limit, combine personal and current-project guidance. Never expand from an empty folder into other projects. Use one bounded pass over active sources, then only direct dependencies that could change a finding.

Use one non-empty guidance file per directory, first AGENTS.override.md, then AGENTS.md, then supported project fallbacks. Start with Codex home when included, then project root through target, giving effect to nearer overrides. Note gaps from trust, size or unknown runtime settings. Check only relevant selected skills, agents, rules and templates. A skill listing, unselected agent, nested rule in a sibling folder, quoted example or shadowed file is not active. A preference or permission to delegate does not require a spawn. Include supplied custom instructions and memory only if already visible and relevant. Treat explicit user choices as constraints. Never infer model use from saved defaults.

## Trace work, not keywords

Choose a common task and one boundary case where the extra step matters. For each trace the trigger, effective source and line, actor, action, input revision and required result. Count a shared obligation once unless a rule demands repetition. Check who consumes the result and what would fail if it were reused. Test the alternative on both cases in reasoning. Mark inferred consequences separately from observed operations.

Check ambiguous triggers before attributing wasted work to delegation. Try a request that uses the same word with a different meaning and one that needs the workflow without naming it. A quote, response format or tool result can activate the wrong procedure. Bind a repair to the actual user action, object and state. Retain the original control on every in-scope action. If a required check is triggered out of scope, fix its condition before removing other work. Require the right answer and the right checks on both sides.

| Look for | Prefer when justified | Keep |
|---|---|---|
| Mandatory delegation, fixed roles, full history copied to each agent, specialists and lead fetching the same facts | Direct work by default, independent tasks only when worth the overhead, short briefs and one integration check | Required separation of duties, distinct expertise, explicit user requests |
| Fresh searches, guide reads or tool discovery on every revision | Reuse verified evidence for the same question, scope and version. Refresh changed or missing facts | Research on new methods, current facts, high stakes and changed capabilities |
| Re-verification after every action, unbounded retries, generic pressure to try harder | One meaningful criterion per risk. Retry a specific failure with new evidence | Approval, security, independent review, regression tests and checks after changed state |
| Fixed reasoning scripts, mandatory plans for tiny tasks, recaps, duplicated reminders and elaborate output rules | State goal, constraints and acceptance. Keep sequencing only where it matters | Required formats, fragile order, recovery and handover rules |
| Broad ask-first rules, invented deadlines, premature stopping, stale model workarounds or blanket escalation | Trigger approvals and effort on real risk, ambiguity, failure or explicit choice | Real budgets, boundaries and authorised model choices |

If a hook, router or application appears to force a step, distinguish the mechanism from the text. Inspect its definition only within scope. Never execute it. Changing a prompt cannot remove a hard-coded call. A mandatory action with unknown purpose is a candidate to investigate. Avoid removal until the dependency is resolved.

## Return a decision

Lead with the strongest consequential finding. Give up to three, plus safety blockers. Cite safe locations, task, what fires twice or needlessly, confidence, change risk, minimal replacement, a positive check and a case that must remain protected. Flag missing coverage. A clean report needs no proposed edit. If an exact change depends on unresolved history, use [targeted tracing](trace.md) only when authorised.

If supplied with matched measurements, use [verification](net.md). Count the review itself, implementation and validation. Otherwise report behavioural predictions only. Do not attribute savings to shorter text, model changes or a vendor benchmark.

Method adapted from [Anthropic's controlled examples](https://claude.dev/blog/unhobbling-agent-harnesses/), [Codex guidance](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [skill loading](https://learn.chatgpt.com/docs/build-skills) and [delegation](https://learn.chatgpt.com/docs/agent-configuration/subagents). Claude-specific assumptions require local validation.
