"""Bounded, read-only Codex inventory. Input is trusted, explicitly selected local roots.
Outputs only counts and ordinal positions. Python 3.11+, run with -I -B.
"""
import sys, os, re, json, stat, hashlib, tomllib
from collections import Counter, deque
from pathlib import Path

MAX_FILE = 256 * 1024
MAX_BYTES = 8 * 1024 * 1024
MAX_ENTRIES = 120000
SKIP = set(""".git .svn .hg .venv venv env vendor node_modules .yarn .pnpm-store
__pycache__ target build dist .next .cache cache caches generated tmp temp .tmp
sessions archived_sessions backups backup .aws .ssh .gnupg credentials .credentials
secrets .secrets private logs log .system .env .history .trash .idea .vscode
outputs output work .local .config profile profil browser .browser data .data
site-packages bower_components archive archives .cache ms-playwright .playwright
node_modules.old tmpfiles""".split())
GUIDES = ('AGENTS.override.md', 'AGENTS.md')
ADVICE = re.compile(r'\b(?:prompt-audit|agents\.md|state\.md|handover\.md)\b', re.I)
MODEL = re.compile(r'\b(?:sol|astra|terra|luna|ultra|xhigh)\b', re.I)


def unsafe(s):
    return (stat.S_ISLNK(s.st_mode) or
            bool(getattr(s, 'st_file_attributes', 0) & (0x400 | 0x1000 | 0x40000 | 0x400000)))


def root_path(value):
    if (not isinstance(value, str) or not value or '\0' in value or
            value.startswith(('//', '\\\\')) or len(value) > 4096):
        raise ValueError()
    p = Path(value)
    if not p.is_absolute() or not p.name or '..' in p.parts or p == Path.home():
        raise ValueError()
    if os.name == 'nt' and (not re.fullmatch('[A-Za-z]:', p.drive) or
                            any(':' in a or a.endswith((' ', '.')) for a in p.parts[1:])):
        raise ValueError()
    for part in list(reversed(p.parents)) + [p]:
        info = part.lstat()
        if unsafe(info) or not stat.S_ISDIR(info.st_mode):
            raise ValueError()
    return p


def load_file(p, counts, budget):
    try:
        info = p.lstat()
        if (unsafe(info) or not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                or info.st_size > MAX_FILE or budget[0] + info.st_size > MAX_BYTES):
            counts['skipped_file'] += 1
            return None
        with p.open('rb') as f:
            st = os.fstat(f.fileno())
            if not os.path.samestat(info, st) or st.st_nlink != 1:
                raise ValueError()
            raw = f.read(MAX_FILE + 1)
        budget[0] += len(raw)
        if len(raw) != info.st_size or b'\0' in raw:
            raise ValueError()
        counts['files_read'] += 1
        return raw.decode('utf-8-sig')
    except (OSError, ValueError):
        counts['read_errors'] += 1
        return None


def config(text, c):
    try:
        d = tomllib.loads(text)
    except (ValueError, RecursionError):
        c['invalid_toml'] += 1
        return
    for name in ('mcp_servers', 'plugins', 'profiles', 'projects'):
        entries = d.get(name)
        if isinstance(entries, dict):
            c[name + '_declared'] += len(entries)
            c[name + '_disabled'] += sum(isinstance(v, dict) and v.get('enabled') is False for v in entries.values())
    for name in ('model', 'model_reasoning_effort', 'service_tier', 'agents', 'hooks',
                 'sandbox_mode', 'approval_policy', 'project_doc_max_bytes',
                 'project_doc_fallback_filenames', 'project_root_markers', 'features', 'memories'):
        if name in d:
            c['sets_' + name] += 1


def inventory(values, *, home=None, personal=None):
    if type(values) is not dict or set(values) != {'global', 'roots'} or type(values['global']) is not bool:
        raise ValueError()
    roots = values['roots']
    if type(roots) is not list or len(roots) > 100 or not (values['global'] or roots):
        raise ValueError()
    requests = [('project', p) for p in roots]
    if values['global']:
        personal = personal or Path.home() / '.agents' / 'skills'
        home = home or os.getenv('CODEX_HOME') or Path.home() / '.codex'
        requests = [('home', str(home)), ('personal', str(personal))] + requests
    seen, digests, result = {}, {}, []

    for ordinal, (role, value) in enumerate(requests):
        c = Counter()
        row = {'index': ordinal, 'scope': role, 'counts': c}
        result.append(row)
        try:
            root = root_path(value)
        except FileNotFoundError:
            row['status'] = 'absent'
            continue
        except (OSError, ValueError, TypeError):
            row['status'] = 'unavailable'
            continue
        if root in seen:
            row.update(status='duplicate', of=seen[root])
            continue
        sensitive = {'.codex','.agents','.aws','.ssh','.gnupg','.git','secrets','.secrets','credentials','.credentials'}
        if (role == 'project' and (root.name.lower() in SKIP or any(part.lower() in sensitive for part in root.parts[1:])
                or root in Path.home().parents)):
            row['status'] = 'excluded'
            continue
        seen[root] = ordinal
        todo = deque([root])
        budget = [0]
        while todo:
            here = todo.popleft()
            parts = tuple(s.lower() for s in here.relative_to(root).parts)
            at_root = here == root
            guides = {}
            try:
                if unsafe(here.lstat()):
                    c['links_or_offline'] += 1
                    continue
                with os.scandir(here) as items:
                    for item in items:
                        if c['entries'] >= MAX_ENTRIES:
                            c['capped'] += 1
                            todo.clear()
                            break
                        c['entries'] += 1
                        s, p = item.name.lower(), Path(item.path)
                        if s in SKIP or s.startswith(('.env.', 'backup-', 'secrets.')):
                            c['excluded'] += 1
                            continue
                        if role == 'home' and at_root and s not in (
                                'agents.md', 'agents.override.md', 'config.toml', 'hooks.json',
                                'requirements.toml', 'agents', 'rules', 'prompts', 'skills', 'automations', 'hooks'):
                            continue
                        try:
                            info = item.stat(follow_symlinks=False)
                        except OSError:
                            c['read_errors'] += 1
                            continue
                        if unsafe(info):
                            c['links_or_offline'] += 1
                            continue
                        if stat.S_ISDIR(info.st_mode):
                            if s.startswith('.') and s not in ('.codex', '.agents', '.github'):
                                c['excluded'] += 1
                            elif len(parts) >= 16:
                                c['depth_cap'] += 1
                            else:
                                if s in ('.codex','.agents','skills','agents','prompts','rules'):
                                    todo.appendleft(p)
                                else:
                                    todo.append(p)
                            continue
                        if not stat.S_ISREG(info.st_mode):
                            continue
                        codex = role == 'home' and at_root or bool(parts and parts[-1] == '.codex')
                        guide = next((k for k in GUIDES if os.path.normcase(k) == os.path.normcase(item.name)), None)
                        category = None
                        if guide and role != 'personal' and (role != 'home' or at_root):
                            category = 'guidance'
                        elif s == 'skill.md' and (role == 'personal' or 'skills' in parts):
                            category = 'skills'
                        elif codex and s == 'config.toml':
                            category = 'config'
                        elif codex and s in ('hooks.json', 'requirements.toml'):
                            category = 'hooks' if s.endswith('json') else 'requirements'
                        elif role == 'home' and parts[:1] == ('automations',) and s == 'automation.toml':
                            category = 'schedules'
                        elif (role == 'home' or '.codex' in parts or '.agents' in parts) and parts:
                            if parts[-1] in ('agents', 'rules', 'prompts') and p.suffix.lower() in ('.md', '.toml', '.rules'):
                                category = parts[-1]
                        if not category:
                            continue
                        c[category] += 1
                        data = load_file(p, c, budget)
                        if data is None:
                            if guide:
                                guides[guide] = None
                            continue
                        if category == 'config':
                            config(data, c)
                        if category == 'schedules':
                            try:
                                state = tomllib.loads(data).get('status')
                                c['schedule_' + (state.lower() if state in ('ACTIVE','PAUSED','DELETED') else 'unknown')] += 1
                            except (ValueError, RecursionError):
                                c['invalid_toml'] += 1
                        if category in ('guidance', 'skills', 'agents', 'prompts', 'schedules', 'hooks'):
                            if ADVICE.search(data):
                                c['reference_candidates'] += 1
                            if MODEL.search(data):
                                c['model_mentions'] += 1
                            if re.search(r'\bprompt-audit\b', data, re.I):
                                c['audit_mentions'] += 1
                        if guide:
                            guides[guide] = data
            except OSError:
                c['read_errors'] += 1
            if guides:
                available = [v for k in GUIDES if k in guides and (v := guides[k]) != '' and (v is None or v.strip())]
                if not available:
                    c['empty_guidance_dirs'] += 1
                elif None in available:
                    c['uncertain_guidance_dirs'] += 1
                else:
                    c['root_candidate' if at_root else 'nested_candidates'] += 1
                    c['shadow_candidates'] += len(available)-1
                    chosen = available[0].strip()
                    c['over_32k'] += int(len(chosen.encode()) > 32768)
                    key = hashlib.sha256(chosen.encode()).digest()
                    digests.setdefault(key, set()).add(ordinal)
        row['status'] = 'partial' if any(c[k] for k in (
            'capped','depth_cap','links_or_offline','read_errors','invalid_toml','skipped_file')) else 'inventory'
    return {'sources': result, 'matching_guidance_groups': sorted(
        sorted(group) for group in digests.values() if len(group) > 1),
        'nested_root_pairs': [[a,b] for p,a in seen.items() for q,b in seen.items() if p in q.parents]}


if __name__ == '__main__':
    try:
        if len(sys.argv) != 1:
            raise ValueError()
        raw = sys.stdin.buffer.read(131073)
        if len(raw) > 131072:
            raise ValueError()
        print(json.dumps(inventory(json.loads(raw.decode('utf-8-sig'))), separators=(',', ':')))
    except Exception:
        sys.exit('Inventory unavailable. Check selected local roots, interpreter and input format.')
