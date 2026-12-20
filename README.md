# Prompt Audit for Codex

Find conflicting instructions, see where Codex spends tokens, and check whether a cheaper setup still does the job. Get a read-only report with evidence, priorities and suggested edits.

**[Download ZIP](https://github.com/bisamratte123-boop/codex-prompt-audit/archive/refs/tags/v0.1.0.zip)** · [Six commands](#six-commands) · [Privacy](#privacy) · [Troubleshooting](#troubleshooting)

## Install with one prompt

Copy this into **Codex** on desktop, in the CLI or in your IDE. It installs the skill for your user account.

```text
Use $skill-installer to install https://github.com/bisamratte123-boop/codex-prompt-audit/tree/v0.1.0/skills/prompt-audit
```

Approve the download if prompted. Open a new chat in a project you control. If the skill is missing, restart Codex.

## Try it

Paste this into the new chat.

```text
$prompt-audit project
```

This checks project instructions, skill references and conflicting rules. It leaves files unchanged and skips your session history. Try it on a small project with an `AGENTS.md` file.

> **Example finding**  
> `AGENTS.md:18` tells contributors to run `npm run check`. The project defines only `npm run lint` and `npm test`. Check whether both steps are required before replacing the missing command.

## Six commands

| Paste into Codex | What you get |
| --- | --- |
| `$prompt-audit project` | Review the current project or a folder you specify. |
| `$prompt-audit global` | Check personal instructions, settings and model defaults. |
| `$prompt-audit full` | Find conflicts between your global setup and the current project. |
| `$prompt-audit usage` | Review recorded model calls, caching, subagents and tool activity across your own local profile. See [privacy](#privacy) first. |
| `$prompt-audit verify` | Compare matched before-and-after results, quality checks and costs. Supply two comparable results or a change time. |
| `$prompt-audit benchmark` | Prepare fictional test cases and score supplied answers. Ask separately for live runs, which use your model allowance. |

Need a narrower check? Add a sentence after the command.

```text
$prompt-audit full
Which instructions cause duplicate work? Keep every required safety and quality check. Show the smallest safe edits without applying them.
```

## Requirements

- Codex with local skill support. This is a community skill.
- For the bundled analysis and scoring tools, use [Node.js](https://nodejs.org/) 22 or newer. Tested on Node.js 24 on Windows. No npm packages, extra API key or background service required.
- Recent Git is optional for local revision history. You can supply an earlier snapshot instead.

## Install manually

1. [Download v0.1.0](https://github.com/bisamratte123-boop/codex-prompt-audit/archive/refs/tags/v0.1.0.zip) and extract it.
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
- Global and dependency checks may inspect local instruction files, references, schedule definitions and Git history in scope. Installation does not change model defaults or permissions.
- Tool activity can overlap. The report separates raw tokens, estimated credits and account limits. It cannot assign exact plan charges to a plugin or guarantee savings.

## Troubleshooting

**Skill already exists?** Check for an existing copy in `$CODEX_HOME/skills` (usually `~/.codex/skills`), your user skills folder and the project. Back up local edits before replacing a copy. Keep one installation.

**Installer unavailable?** Use the manual steps above. If your organisation restricts local skills, check its policy.

**No usage records?** Session formats and retention vary. Missing data means the audit cannot establish usage. Project checks still work.

**Want to remove it?** Remove just the installed `prompt-audit` folder and restart Codex. No background tasks are installed.

## For contributors

Run the included check from the repository root with `node --test tests/smoke.test.cjs`. It uses temporary fictional data and does not read your Codex history or call a model.

When reporting a problem, include the command, operating system and a small fictional example. Keep real conversation logs, private paths and configuration files out of public issues.
