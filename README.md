# Prompt Audit for Codex

Find conflicting instructions, check which settings apply across ChatGPT and Codex, and see where your evidence is incomplete. Start with a single project. Broader reviews use only the tools and access available to you.

**[Try v0.4.0-rc.1](https://github.com/bisamratte123-boop/codex-prompt-audit/releases/tag/v0.4.0-rc.1)** · [First-use benchmark](benchmarks/first-use.md) · [Method and answer key](benchmarks/method.md) · [Session data](benchmarks/trials.csv)

In one controlled test with 20 requests, a simulated first-time user starting with Astra Xhigh for every request used **57.7% fewer estimated standard credits and 33.5% more tokens** after adopting model and instruction changes, including setup. All four setups passed 20/20. Model choice and cache reuse mattered most. With a common cache rate of 50%, the estimated reduction was 34.6%. These results apply to this workload. Installing the skill alone does not change your settings.

**Stable v0.3.0** · Review 37 areas in depth, compare changes against a private local baseline, run offline tests and compare the cost of work that meets your quality requirements.

**[Download ZIP](https://github.com/bisamratte123-boop/codex-prompt-audit/archive/refs/tags/v0.3.0.zip)** · [Commands](#commands) · [Privacy](#privacy) · [Troubleshooting](#troubleshooting)

## Install with one prompt

For a new installation, choose **one** version and paste its prompt into Codex on desktop, in the CLI or in your IDE. Both install for your user account.

**Release candidate v0.4.0-rc.1** · Try the narrower default review and net usage calculator.

```text
Use $skill-installer to install https://github.com/bisamratte123-boop/codex-prompt-audit/tree/v0.4.0-rc.1/skills/prompt-audit
```

**Stable v0.3.0**

```text
Use $skill-installer to install https://github.com/bisamratte123-boop/codex-prompt-audit/tree/v0.3.0/skills/prompt-audit
```

Approve the download if prompted. Open a new chat in a project you control. If the skill is missing, restart Codex.

**Upgrading?** Find the active copy first. Back up local changes outside the skills folders. Follow the [manual steps](#install-manually) to replace that copy with the complete new folder. Avoid merging old scripts into the new installation.

## Try it

Paste this into the new chat.

```text
$prompt-audit project
```

This checks project instructions, skill references and conflicting rules. It leaves files unchanged and skips your session history. Try it on a small project with an `AGENTS.md` file.

> **Example finding**
> `AGENTS.md:18` tells contributors to run `npm run check`. The project defines only `npm run lint` and `npm test`. Check whether both steps are required before replacing the missing command.

## Commands

### Six commands

These original modes are available in every version.

| Paste into Codex | What you get |
| --- | --- |
| `$prompt-audit project` | Review the current project or a folder you specify. |
| `$prompt-audit global` | Check personal instructions, settings and model defaults. |
| `$prompt-audit full` | Find conflicts between your global setup and the current project. |
| `$prompt-audit usage` | Review recorded model calls, caching, subagents and tool activity across your own local profile. See [privacy](#privacy) first. |
| `$prompt-audit verify` | Compare matched before-and-after results, quality checks and costs. Supply two comparable results or a change time. |
| `$prompt-audit benchmark` | Prepare fictional test cases and score supplied answers. Ask separately for live runs, which use your model allowance. |

### Cross-platform reviews

| Paste into Codex | What you get |
| --- | --- |
| `$prompt-audit chatgpt` | Check accessible ChatGPT settings, projects, memory, apps and scheduled work. |
| `$prompt-audit codex` | Review Codex projects, clients, cloud settings, extensions and usage. |
| `$prompt-audit ecosystem` | Compare both platforms and check for duplicate work and gaps in handovers. |
| `$prompt-audit efficiency` | Compare workload, retries, tools and outcomes across platforms. |

### In-depth reviews and tests

| Paste into Codex | What you get |
| --- | --- |
| `$prompt-audit deep` | Review all 37 areas and see which checks were verified, sampled, partial, awaiting evidence, blocked or inapplicable. |
| `$prompt-audit changes` | Compare current evidence with your latest local baseline. Recheck unresolved issues. |
| `$prompt-audit test` | Check the review logic on fictional examples without querying your accounts. |
| `$prompt-audit performance` | Compare matched tasks using cost, acceptance, retries, rework and required checks. |

For a first baseline, ask Codex to run `$prompt-audit deep` and save a private local checkpoint. Future comparisons are read-only unless you request another save. A coverage count tells you how much the audit could verify. It does not rate the health of your setup.

Need a narrower check? Add a sentence after the command.

```text
$prompt-audit full
Which instructions cause duplicate work? Keep every required safety and quality check. Show the smallest safe edits without applying them.
```

## Requirements

- Codex with local skill support. This is a community skill.
- The helper scripts use [Node.js](https://nodejs.org/) 22+ and [Python](https://www.python.org/) 3.11+. The release tests ran on Windows with Node.js 24 and Python 3.12. No third-party libraries are required.
- Account checks depend on authorised read access through connected tools or signed-in interfaces. The skill cannot grant itself access.
- Recent Git is optional for local revision history. You can supply an earlier snapshot instead.

## Install manually

1. [Download v0.3.0](https://github.com/bisamratte123-boop/codex-prompt-audit/archive/refs/tags/v0.3.0.zip) and extract it.
2. Open the extracted repository, then open `skills`. Copy the **entire** `prompt-audit` folder to **one** of the locations below.
3. Make sure `SKILL.md` sits directly inside `prompt-audit`. Open a new Codex chat.

| Scope | Destination folder |
| --- | --- |
| Windows user | `%USERPROFILE%\.agents\skills\prompt-audit` |
| macOS or Linux user | `~/.agents/skills/prompt-audit` |
| One project only | `.agents/skills/prompt-audit` inside the repository |

Create missing parent folders if needed. See [OpenAI's skill documentation](https://learn.chatgpt.com/docs/build-skills).

## Privacy

- Check the [skill instructions](skills/prompt-audit/SKILL.md) and [helper code](skills/prompt-audit/scripts) before use. You can download, install and use this skill with Codex.
- The helpers have no upload step. Codex can send selected context and tool results to your configured model provider. Use only data you are allowed to process.
- **Usage mode** reads local Codex session records and archives across projects in your profile. It reports aggregates. Skip this on a shared profile. For a private comparison, give `verify` only the counters and acceptance results you want compared.
- Wider reviews may inspect settings, permissions, project lists, schedule metadata and conversation metadata within the requested scope. You can exclude sources. Missing access leaves a gap in the report.
- Local session analysis requires your explicit permission. For a broader review, specify whether to include your own local history. Keep other people's records out of scope.
- An optional [local checkpoint](skills/prompt-audit/references/deep.md) stores timestamps, evidence categories, counts and file fingerprints. Keep it private and outside the skill folder. Saving requires your permission. No recurring monitor is installed.
- Global and dependency checks may inspect local instruction files, references, schedule definitions and Git history in scope. Installation does not change model defaults or permissions.
- Tool activity can overlap. The report separates raw tokens, estimated credits and account limits. It cannot assign exact plan charges to a plugin or guarantee savings.

## Troubleshooting

**Skill already exists?** Check for an existing copy in `$CODEX_HOME/skills` (usually `~/.codex/skills`), your user skills folder and the project. Back up local edits before replacing a copy. Keep one installation.

**Installer unavailable?** Use the manual steps above. If your organisation restricts local skills, check its policy.

**No usage records?** Session formats and retention vary. Missing data means the audit cannot establish usage. Project checks still work.

**Want to remove it?** Remove just the installed `prompt-audit` folder and restart Codex. No background tasks are installed.

## For contributors

From the repository root, run the offline checks with trusted local interpreters. These tests use temporary fictional data. The hard-link check needs a filesystem that supports hard links.

```text
python -I -B skills/prompt-audit/scripts/review.py test test
python -I -B tests/wide_test.py
python -I -B tests/local_depth_test.py
python -I -B tests/review_test.py
node --test tests/smoke.test.cjs tests/streams.test.cjs tests/history.test.cjs tests/performance.test.cjs tests/pairing.test.cjs
```

When reporting a problem, include the command, operating system and a small fictional example. Keep real conversation logs, private paths and configuration files out of public issues.
