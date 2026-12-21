# Prompt Audit for Codex

**Free for personal and business use** · [Licence](LICENSE) · **v0.5.0** · [Download ZIP](https://github.com/bisamratte123-boop/codex-prompt-audit/archive/a0f993ee9b5125551191cf7736430fbc1269c2c8.zip) · [Commands](#commands) · [Benchmark](benchmarks/first-use.md) · [Privacy](#privacy) · [Verification](#verification)

Find conflicting instructions, stale commands and rules that make Codex repeat work. The default review checks one project, suggests up to three changes and leaves your files alone.

**Example:** Your root instructions require a full test run after every edit. A nested rule says to check links only for documentation changes. Prompt Audit flags the conflict, shows where both rules apply and suggests how to clarify which checks are mandatory. You decide whether to make the edit.

## Install with one prompt

For a fresh installation, review the [skill files](skills/prompt-audit) and paste this into Codex.

```text
Use $skill-installer to install https://github.com/bisamratte123-boop/codex-prompt-audit/tree/a0f993ee9b5125551191cf7736430fbc1269c2c8/skills/prompt-audit
```

Approve the download if prompted. Open a new chat in a project you control and enter `$prompt-audit project`. Restart Codex if the skill does not appear.

**Upgrading an existing installation?** Back up any local edits outside the skill folders. [Download v0.5.0](https://github.com/bisamratte123-boop/codex-prompt-audit/archive/a0f993ee9b5125551191cf7736430fbc1269c2c8.zip) and replace only the existing `prompt-audit` folder with the one under `skills`. Keep one active copy. See [manual installation](#install-manually).

## What changed in v0.5.0

- Run `$prompt-audit efficiency` to trace unnecessary lookups, ambiguous triggers and repeated work after delegation. See the [review method](skills/prompt-audit/references/efficiency.md).
- Use `$prompt-audit workload` for the previous cross-platform review.
- The [instruction comparison](skills/prompt-audit/references/net.md) checks matched conditions, quality and adoption costs before reporting savings.

## First-use benchmark

This historical study tested the v0.4.0 candidate. In one controlled simulation, a user started with Astra Xhigh for every request. We applied proposed instruction changes and used Sol Medium on 18 of 20 requests. All four configurations passed 20/20.

Including setup, estimated standard credits fell from 73.70 to 31.14 (57.7% lower) while total tokens rose 33.5%. Model choice and cache reuse mattered most. At an equal 50% cache rate the estimated reduction was 34.6%. These numbers apply to this workload. Installing the skill alone does not change your settings.

[Read the study](benchmarks/first-use.md) · [Method and answer key](benchmarks/method.md) · [Session data](benchmarks/trials.csv)

## When to use it

Try it when Codex repeats the same mistake, loads unrelated material, or starts following a stale rule. If your setup works and the instructions have not changed, skip the audit. Running it consumes model usage. The cost of the review can exceed the savings from a change.

## Install manually

Inspect the source and use a trusted archive. Extract it and copy the entire `skills/prompt-audit` folder to **one** of the following destinations. Keep `SKILL.md` directly inside `prompt-audit`.

| Scope | Destination |
| --- | --- |
| Windows user | `%USERPROFILE%\.agents\skills\prompt-audit` |
| macOS or Linux user | `~/.agents/skills/prompt-audit` |
| One project | `.agents/skills/prompt-audit` in the project |

Already installed? Check the project, user skills folder and `$CODEX_HOME/skills` (usually `~/.codex/skills`). Review local edits and back up your active copy outside skill discovery. Replace just that folder. Avoid duplicate installations. Open a fresh chat and restart Codex if needed. To roll back, restore the saved folder after checking for later edits. [Codex skill documentation](https://learn.chatgpt.com/docs/build-skills)

## Try it

In a project you control, enter

```text
$prompt-audit
```

The default uses already available context plus at most two batches of targeted reads, six additional files and 12 KiB combined. These are instructions to the assistant. They cannot cap tokens or charges. The quick review skips subagents, automatic research, Git history, accounts and usage records. A partial review reports what it could not check.

> Example finding · AGENTS.md line 18 calls `npm run check`. That script is missing. Confirm which tests are required before changing the command. Keep the release gate intact.

## Commands

Choose one mode for a specific question. You never need to run the whole list.

### Six commands

| Command | Use it when |
| --- | --- |
| `$prompt-audit project` | You want the same quick review as the bare command. Name a file or folder to narrow it. |
| `$prompt-audit global` | The issue appears across projects and may come from personal instructions. |
| `$prompt-audit full` | Personal and project instructions may conflict. This can require more context. |
| `$prompt-audit usage` | You explicitly want a cross-project review of your own local session counters. Read [privacy](#privacy) first. |
| `$prompt-audit verify` | You have matched before and after results, including retries, checks and overhead. |
| `$prompt-audit benchmark` | You want fictional cases and offline scoring. Live model comparisons need a separate request. |

### Advanced modes

**Account and multi-project reviews may use substantial allowance.** Narrow the question first. These modes require an explicit request. The default budget for broad reviews is three sampled projects per platform and 12 external reads or UI interactions overall. A requested history inventory stops after three pages per list by default. A partial inventory can miss issues.

| Command | Purpose |
| --- | --- |
| `$prompt-audit codex` | Inspect selected Codex clients, tools, projects and cloud configuration. |
| `$prompt-audit chatgpt` | Check accessible ChatGPT settings, projects, memory and apps. |
| `$prompt-audit efficiency` | Trace extra work across personal and project rules. Add `global` for personal rules alone. |
| `$prompt-audit workload` | Review duplicated work across platforms (formerly `efficiency`). |
| `$prompt-audit ecosystem` | Compare workflows and handovers on both platforms. |
| `$prompt-audit deep` | Assess evidence for up to 37 areas. Expect gaps. Coverage is separate from quality. |
| `$prompt-audit changes` | Check for a usable local baseline first. Without one, stop. With one, focus on changed and unresolved evidence. |
| `$prompt-audit test` | Exercise the decision logic on fictional inputs without querying accounts. |
| `$prompt-audit performance` | Compare matched outcomes, acceptance, retries and costs using supplied observations. |

For a first checkpoint, explicitly request a deep review and a private local save. Version 0.5.0 reads the existing v0.3.0 checkpoint format. Nothing runs on a schedule.

## Did a change save usage?

Compare equivalent tasks and quality checks before and after a change. Count the review, edits, validation, mistakes and retries once each. Check cached input separately. A lower token total can still cost more. [Calculate the net result locally](skills/prompt-audit/references/net.md) using complete observations. A clean audit with no change costs usage too. No savings are guaranteed.

## Privacy

- Inspect the [instructions](skills/prompt-audit/SKILL.md) and [helpers](skills/prompt-audit/scripts). Use only authorised data. Selected context and tool results can reach your configured model provider.
- Local history analysis requires an explicit request. It can read session and archive records across projects in your profile. Skip it on shared profiles. For a private comparison, supply only anonymous measurements.
- Broader modes may use available account settings, conversation metadata, project lists and Git history. Missing access limits coverage. Installation grants no account permissions.
- Optional local checkpoints include timestamps, evidence categories, counts and file fingerprints. Keep them private and separate from the skill. Do not share logs, personal paths or live configuration in issues.

## Verification

The quick review requires a Codex client with skill support. For the optional local helpers use trusted Python 3.11+ and Node.js 22+. The bundled helpers use the standard libraries. Git is optional for selected history checks.

From the extracted package root, run these checks on temporary fixtures. The file safety test requires local hard links. They never start a live model benchmark.

```text
python -I -B skills/prompt-audit/scripts/review.py test test
python -I -B tests/wide_test.py
python -I -B tests/local_depth_test.py
python -I -B tests/review_test.py
python -I -B tests/scope_test.py
node --test tests/smoke.test.cjs tests/streams.test.cjs tests/history.test.cjs tests/performance.test.cjs tests/pairing.test.cjs tests/net.test.cjs tests/efficiency.test.cjs
```

## Free use and redistribution

You can use Prompt Audit for free, including at work and for paid client audits. You can also modify it and share it for free under the [Free Use Licence](LICENSE). Include the licence and identify changes when sharing a copy, including copies from older release archives. Those archives predate the licence, so include a copy of the licence linked here when sharing them.

This is source-available software. Selling the skill, bundling it in a paid product or charging for access to it requires separate written permission from the copyright holder. The licence covers v0.5.0 and earlier releases. No purchase is required to use this GitHub version.

## Share a result

Did an audit change how much work Codex did? Open a [GitHub issue](https://github.com/bisamratte123-boop/codex-prompt-audit/issues) with a small fictional example or anonymised summary. Include the skill version, the rule you changed, which checks passed and whether usage rose or fell. Mention any changes in model or task difficulty. Reports of no improvement are useful too. Omit logs, secrets, private paths and customer data.
