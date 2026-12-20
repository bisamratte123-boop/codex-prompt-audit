# Deep local inventory

Use the same trusted interpreter and explicit local-root selection as [Codex inventory](codex.md). Add the optional boolean `deep` to the stdin request. Omission and `false` retain the original inventory. Example for a bounded global review

```powershell
'{"global":true,"roots":[],"deep":true}' | python -I -B scripts/inventory.py
```

Do not send project paths outside the local tool. The helper emits only fixed counter labels, source ordinals, status and aggregate fingerprints. It does not run audited code, resolve remote resources, launch commands, load arbitrary linked files or report file or skill names. Keep results local.

## Instruction discovery candidates

For each inspected project, the deep counters select the first non-blank guidance candidate per directory in override, standard and observed configured fallback order. Only simple, local Markdown filenames are supported as fallbacks. Unsafe or unsupported names are counted without opening them. Selected-root guidance contributes to every candidate chain. Guidance lower in the tree is conditional on the working directory. The root and directories with selected guidance are representative chain endpoints.

Counts identify exact duplicate shadow text, differing shadow text, duplicate guidance along a chain, and literal opposing imperative lines on the same normalised action. These are candidates for review. Different text alone establishes no contradiction. Chains include the observed global guidance for overlap checks when available. The project size checks compare the sum of full selected-file bytes against the observed trusted configured limit or default 32 KiB. Actual separators, truncation, runtime layering and working-directory selection require verification.

Project trust is derived only from a matching entry in the selected home config if available. The helper counts uncertain trust, fallback and size settings, custom root markers and profile settings. A project config with unknown or untrusted status contributes possible fallbacks to the candidate discovery. Its size setting is conditional. The scan cannot establish which profile, managed constraints or project root resolution was active. In a project-only review, global discovery settings and global guidance remain unknown.

## Static findings

- Target counters check conventional Markdown links and structured `config_file` entries using only in-root filesystem metadata. A target may exist, be missing, be blocked, be external or refer to an unverified anchor. File contents and fragments are never verified by this check. Escaped or complex targets are unsupported. The check stops after 4,096 targets per root and counts further candidates without inspecting them.
- Hook JSON and conventional configuration or agent TOML receive basic parsing checks. Simple skill frontmatter receives metadata checks. These are limited static checks, without full schema or YAML validation.
- Fixed counters flag permissive approval or sandbox settings, shell and command indicators, and risky command examples. MCP counters distinguish local and remote declarations, obvious shape issues and the presence of authentication-related fields. No field values leave the scanner. Static indicators require human context, and never establish execution, permission, connectivity or unsafe behaviour.
- Duplicate skill metadata names are counted within each root. Repeated anonymous source groups indicate matches across roots. Separate different-content groups distinguish divergent copies. Overlapping roots can count the same physical file and must be interpreted with the nested-root pairs.

## Local incremental comparison

Each scanned source has a `deep` object with `fingerprint` (64 hexadecimal characters), `fingerprint_files` and `fingerprint_complete`. The SHA-256 fingerprint aggregates all relevant conventional files observed by this scan, using root-relative names and exact file bytes, including whitespace and encoding. File entries are sorted and absolute roots are excluded. It is stable under relocation of an otherwise identical observed tree. Changes to selected files, additions and removals affect the aggregate. Blocked or unread relevant entries and links encountered during traversal are represented by names with missing-content markers.

Compare only results from equivalent scanner versions, scopes and discovery settings. An incomplete fingerprint does not establish equality. Existing scan bounds and exclusions still apply. Link checking has its own cap and its target contents are outside the fingerprint except when independently discovered as conventional files. An unchanged fingerprint cannot establish unchanged live configuration, runtime, trust, linked contents, excluded areas or user intent. Incomplete discovery and static uncertainty require a scoped review before claiming a clean result.
