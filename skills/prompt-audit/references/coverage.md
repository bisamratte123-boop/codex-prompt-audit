# Coverage check

Use [coverage.py](../scripts/coverage.py) from the skill folder for wide reviews. Run `python -I -B scripts/coverage.py plan <mode>` to get the areas, then send anonymous counts on stdin to `python -I -B scripts/coverage.py check <mode>`. Replace the mode with chatgpt, codex, ecosystem or efficiency. Do not write source records to disk. Example for a limited review in PowerShell

```
'{"chatProjects":["tool","inventory",3,3],"projectRules":["ui","sample",1,3],"memoryControls":["ui","review",1,1]}' | python -I -B scripts/coverage.py check chatgpt
```

Each key has [evidence source, depth, inspected, known total]. Use one consistent unit per area, e.g. projects, enabled schedules, permission sets, controls or explicitly defined tests. Use project counts for projectRules, projectSources and nestedRules, including inspected empty fields. A missing total is null. A missing row is unknown. Do not include identifiers, notes, URLs, paths or configuration. If several sources contribute, use the principal one and identify corroboration in the report.

- **tool, ui, file, counter, provided** indicate direct authenticated metadata, visible controls, scoped local files, measured usage or supplied evidence respectively. Supplied snapshots cannot establish live state.
- **review** means the stated question was substantively checked. **inventory** means discovery or mechanical inspection only. **sample** includes any incomplete coverage, unresolved interpretation, unsupported controls or unverified mapping even if all items were counted.
- **absent** requires an authoritative complete empty inventory in scope. **na** needs directly verified non-applicability. Both take two zeroes and a reason in the report. Do not use either for access failures, missing features of an interface or mere silence. A missing meter or incomplete stream is unknown.
- The checker verifies scope, counts and selected dependencies. It rejects malformed or out-of-scope evidence. It cannot verify the truth of evidence or the safety of a setting. A completed check may contain a serious finding. Every partial, absent, inapplicable or unknown item needs a short reason. Never convert coverage counts to a quality score.

If Python is unavailable, apply those same rules manually to the relevant groups below. Include shared areas once. The efficiency subset is chatHistory, chatQuality, localUsage, runtime, schedules, runs, plan, meter, overlap, routing and outcomes.

| Group | Areas |
|---|---|
| ChatGPT | personalization, memoryControls, memoryReview, work, dot, chatProjects, projectRules, projectSources, gpts, chatHistory, chatQuality |
| Codex | localDefaults, runtime, localGuidance, localProjects, nestedRules, skills, agents, hooks, mcp, localSchedules, localUsage, cloudEnvironments, cloudRules, clients |
| Shared | plugins, grants, schedules, runs, dataControls, sharing, plan, meter |
| Ecosystem comparisons | overlap, transfers, routing, outcomes |

Preserve any additional relevant feature or exclusion in the narrative, including product changes since this list was written. For disputed results, identify which source would resolve the difference. No run can establish the contents of private platform internals.
