# Prompt Audit for Codex

You fix a typo in the README. Codex starts the entire test suite. Which instruction told it to do that?

Prompt Audit checks your project instructions, points to the lines behind surprising behaviour and suggests the smallest change worth trying. The default review leaves your files alone.

## Try it in your project

Paste this into Codex to install [v0.5.0](skills/prompt-audit) from a pinned snapshot.

```text
Use $skill-installer to install https://github.com/bisamratte123-boop/codex-prompt-audit/tree/a0f993ee9b5125551191cf7736430fbc1269c2c8/skills/prompt-audit
```

Approve the download if prompted. Open a fresh chat in your project. Restart Codex if the skill is missing. Then ask about a pattern you recognise.

```text
$prompt-audit project Why does a typo fix trigger the full test suite?
```

### What a finding looks like

Suppose your project has these two rules.

| Where | Rule |
| --- | --- |
| `AGENTS.md`, line 8 | Run the full suite after every edit. |
| `AGENTS.md`, line 21 | For documentation-only edits, check links only. |

> **The rules disagree on a README edit.** Line 8 covers every edit, including the exception on line 21. If your team allows the exception, put it in the same rule. Keep all release checks.
>
> **Check the fix** by asking Codex to plan a README typo fix, then a README edit that also changes code. Only the first should take the shortcut.

That example is fictional. A rule can explain a plan. To see what actually ran, you need evidence from the run.

## Where to start

| What you noticed | What to try |
| --- | --- |
| Something feels off in this repo | `$prompt-audit` |
| You suspect a personal rule affects several repos | `$prompt-audit global` |
| Codex keeps looking up the same facts | `$prompt-audit efficiency` |
| You have results from before and after a change | `$prompt-audit verify` |

The quick review gives up to three findings plus any safety issues. It skips account and history checks. Every review uses some of your allowance, so start with one recurring problem. Never paste private logs into an issue.

<details>
<summary>Install manually, upgrade or roll back</summary>

## Install manually

[Download the pinned ZIP](https://github.com/bisamratte123-boop/codex-prompt-audit/archive/a0f993ee9b5125551191cf7736430fbc1269c2c8.zip). Inspect the source first. Extract it and copy the entire `skills/prompt-audit` folder to **one** of the following destinations. Keep `SKILL.md` directly inside `prompt-audit`.

| Scope | Destination |
| --- | --- |
| Windows user | `%USERPROFILE%\.agents\skills\prompt-audit` |
| macOS or Linux user | `~/.agents/skills/prompt-audit` |
| One project | `.agents/skills/prompt-audit` in the project |

Already installed? Check the project, user skills folder and `$CODEX_HOME/skills` (usually `~/.codex/skills`). Review local edits and back up your active copy outside skill discovery. Replace just that folder. Avoid duplicate installations. Approve the download if prompted. Open a fresh chat and restart Codex if needed. To roll back, restore the saved folder after checking for later edits. [Codex skill documentation](https://learn.chatgpt.com/docs/build-skills)

</details>

<details>
<summary>All commands and review limits</summary>

## Commands

The quick review uses already available context plus at most two batches of targeted reads, six additional files and 12 KiB combined. These are instructions to the assistant. They cannot cap tokens or charges. The quick review skips subagents, automatic research, Git history, accounts and usage records. A partial review reports what it could not check.

Choose one mode for a specific question. You never need to run the whole list.

### Common questions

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

</details>

## Privacy

- Inspect the [instructions](skills/prompt-audit/SKILL.md) and [helpers](skills/prompt-audit/scripts). Use only authorised data. Selected context and tool results can reach your configured model provider.
- Local history analysis requires an explicit request. It can read session and archive records across projects in your profile. Skip it on shared profiles. For a private comparison, supply only anonymous measurements.
- Broader modes may use available account settings, conversation metadata, project lists and Git history. Missing access limits coverage. Installation grants no account permissions.
- Optional local checkpoints include timestamps, evidence categories, counts and file fingerprints. Keep them private and separate from the skill. Do not share logs, personal paths or live configuration in issues.

<details>
<summary>How to compare costs and read the benchmark</summary>

## Did a change save usage?

Compare equivalent tasks and quality checks before and after a change. Count the review, edits, validation, mistakes and retries once each. Check cached input separately. A lower token total can still cost more. [Calculate the net result locally](skills/prompt-audit/references/net.md) using complete observations. A clean audit with no change costs usage too. No savings are guaranteed.

## First-use benchmark

This historical study tested the v0.4.0 candidate. In one controlled simulation, a user started with Astra Xhigh for every request. We applied proposed instruction changes and used Sol Medium on 18 of 20 requests. All four configurations passed 20/20.

Including setup, estimated standard credits fell from 73.70 to 31.14 (57.7% lower) while total tokens rose 33.5%. Model choice and cache reuse mattered most. At an equal 50% cache rate the estimated reduction was 34.6%. These numbers apply to this workload. Installing the skill alone does not change your settings.

[Read the study](benchmarks/first-use.md) · [Method and answer key](benchmarks/method.md) · [Session data](benchmarks/trials.csv)

</details>

<details>
<summary>Run the offline tests</summary>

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

</details>

## Licence and feedback

Free for personal use, work and paid client audits. You can share modified copies for free under the [Free Use Licence](LICENSE). Keep the licence and copyright notice, identify your changes and keep the same terms. Selling copies, charging for access or including the skill in a paid bundle requires separate written permission. The licence also covers earlier releases. Include it when sharing older archives.

Found a rule the audit missed? [Open an issue](https://github.com/bisamratte123-boop/codex-prompt-audit/issues) with a fictional example, what you expected and what happened. Please leave out names, private paths and customer data.
