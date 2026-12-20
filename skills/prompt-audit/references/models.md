# Model guidance for prompt audits

Recheck version-sensitive recommendations against the linked sources. Check the effective surface, available model IDs, effort, speed, overrides and dated evidence before using a recommendation. Refresh changed facts from [OpenAI model selection](https://learn.chatgpt.com/docs/model-selection), [Codex models](https://learn.chatgpt.com/docs/models) and [subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents). API guidance informs a test and does not establish desktop behaviour.

| Target | Look for | Test before recommending a change |
|---|---|---|
| GPT-6.2 Sol Medium | Repeated brevity instructions that hide caveats, redundant mandatory planning, avoidable confirmation or deferral | Give a complete outcome, authorisation boundary and acceptance test. Verify completion, self-contained answers and important uncertainty. Preserve authorisation gates. [GPT-6.2 guidance](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra) |
| GPT-6.3 Astra High or Xhigh | Mandatory escalation of simple work, blanket parallelisation or duplicated independent reviews | Compare accepted outcomes with a smaller run. Preserve escalation on ambiguous, high-impact or failed cases. Inspect actual branch counts and cache. Ultra may delegate automatically. [GPT-6.3 guidance](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra) |
| GPT-6.1 Terra | Text-only work routed through a visual tool or an unnecessary chain of conversions | Compare on the original permitted visual. Check small labels, missed elements and safe control selection. Escalate ambiguity and high stakes. Do not remove accessibility or precision checks solely for cost. |
| GPT-6 Luna | Trivial formatting repeatedly sent to a large model, or consequential ambiguous decisions entrusted to extraction alone | Use fixed schemas, missing values, duplicates and adversarial input. Check every field and escalate ambiguity. |

Treat explicit choices, including Persistent, separately from the preferred default. Never create a child only to emulate a cheaper model switch. When the model changes, recheck which failures still reproduce. Route only if the duplicate context and round trip are worth it. Reasoning effort and tool use are not interchangeable. Model recommendations are preferences, never enforceable guarantees.

Writing checks. Keep support in the current conversation where possible. Avoid unsupported promises, unrequested cancellation and generic product copy. Adapt tone and language to the user.

For pricing check current [Standard rates](https://learn.chatgpt.com/docs/pricing) each time. Separate cache, output, speed, credit-equivalent estimates, account meters and actual billed amounts. No permanent model multipliers.
