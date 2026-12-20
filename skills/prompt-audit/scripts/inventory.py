"""Bounded, read-only Codex inventory. Input is trusted, explicitly selected local roots.
Outputs only counts, ordinal positions and optional aggregate root fingerprints.
Python 3.11+, run with -I -B.
"""
import sys, os, re, json, stat, hashlib, tomllib
from collections import Counter, deque
from pathlib import Path

MAX_FILE = 256 * 1024
MAX_BYTES = 8 * 1024 * 1024
MAX_ENTRIES = 120000
MAX_TARGETS = 4096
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


def load_file(p, counts, budget, observe=None):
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
        if observe is not None and len(raw) == info.st_size:
            observe(raw)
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


LINK = re.compile(r'\[[^\[\]\n]*\]\((<[^>\n()]+>|[^\s()]+)(?:[ \t]+[^\n()]*)?\)')
RISK = re.compile(r'\b(?:curl|wget|invoke-webrequest|invoke-expression|iex|sudo|runas|'
                  r'remove-item|del|rm|format|diskpart|chmod|chown|cmd(?:\.exe)?|'
                  r'powershell(?:\.exe)?|pwsh|bash|sh|python(?:\.exe)?|'
                  r'node(?:\.exe)?|npx|uvx)\b|[|;&<>]|\$\(|`', re.I)
APPROVAL = re.compile(r'\b(?:danger-full-access|dangerously-bypass-approvals-and-sandbox|'
                      r'no-approval|skip-approval|bypass(?:[ -]+)approvals|approval(?:s)?[ -]+never)\b', re.I)
RULE_LINE = re.compile(r'^\s*(?:[-*+]\s+|\d+[.)]\s+)?'
                       r'(never|do not|must not|always|must)\s+([^\n]+?)\s*[.!]?$', re.I)


def simple_fallbacks(value):
    if not isinstance(value, list):
        return [], False
    names = []
    valid = True
    for name in value:
        if (isinstance(name, str) and re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]{0,100}\.md', name, re.I)
                and name.lower() not in {x.lower() for x in GUIDES}
                and Path(name).stem.lower() not in SKIP
                and not re.search(r'(credential|password|secret|token|private[-_.])', name, re.I)):
            if os.path.normcase(name) not in {os.path.normcase(x) for x in names}:
                names.append(name)
        else:
            valid = False
    return names, valid


def metadata_target(root, parent, target):
    """Look at in-root path metadata one component at a time, never target contents."""
    target = target.strip('<>').split('#', 1)[0]
    if not target:
        return 'anchor_unknown'
    if re.match(r'^[A-Za-z][A-Za-z0-9+.-]*:', target) and not re.match(r'^[A-Za-z]:', target):
        return 'external'
    if (len(target) > 1024 or '%' in target or '?' in target or '$' in target or '\0' in target
            or target.startswith(('/', '\\', '~')) or ':' in target):
        return 'blocked'
    parts = list(parent.relative_to(root).parts)
    for part in target.replace('\\', '/').split('/'):
        if part == '..':
            if not parts:
                return 'blocked'
            parts.pop()
        elif part not in ('', '.'):
            if (part.lower() in SKIP or part.lower().startswith(('.env.', 'backup-', 'secrets.'))
                    or part.startswith('.') and part.lower() not in ('.codex', '.agents', '.github')
                    or part.endswith((' ', '.'))):
                return 'blocked'
            parts.append(part)
    if not parts:
        return 'exists'
    walk = root
    try:
        for i, part in enumerate(parts):
            walk /= part
            info = walk.lstat()
            if unsafe(info) or (stat.S_ISREG(info.st_mode) and info.st_nlink != 1):
                return 'blocked'
            if i < len(parts) - 1 and not stat.S_ISDIR(info.st_mode):
                return 'missing'
        return 'exists' if stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode) else 'blocked'
    except FileNotFoundError:
        return 'missing'
    except (OSError, ValueError):
        return 'blocked'


def toml_data(data):
    try:
        return tomllib.loads(data)
    except (ValueError, RecursionError):
        return None


def rule_signs(data):
    signs = set()
    for line in data.splitlines():
        match = RULE_LINE.match(line)
        if match:
            action = ' '.join(match[2].lower().split())
            signs.add((action, match[1].lower() in ('never', 'do not', 'must not')))
    return signs


class DeepRoot:
    """Private working state. Only fixed labels, integers, ordinals and a root digest leave it."""
    def __init__(self, root, role, counts, budget, inherited, home_guidance):
        self.root, self.role, self.c, self.budget = root, role, counts, budget
        self.records, self.cached, self.chosen, self.lengths = {}, {}, {}, {}
        self.skill_names = {}
        self.home_guidance = home_guidance
        self.config = None
        self.limit = 32768
        self.fallbacks = []
        self.trust = 'unknown'
        if role != 'personal':
            cfg = root / 'config.toml' if role == 'home' else root / '.codex' / 'config.toml'
            if cfg.parent == root or metadata_target(root, root, '.codex') == 'exists':
                try:
                    cfg.lstat()
                    data = self.read(cfg)
                    self.cached[cfg] = data
                    self.config = toml_data(data) if data is not None else None
                except FileNotFoundError:
                    pass
                except OSError:
                    self.c['deep_config_inaccessible'] += 1
        if role == 'project':
            projects = inherited.get('projects', {}) if isinstance(inherited, dict) else {}
            if isinstance(projects, dict):
                entry = next((v for k, v in projects.items()
                              if os.path.normcase(k) == os.path.normcase(str(root))), {})
                if isinstance(entry, dict) and entry.get('trust_level') in ('trusted', 'untrusted'):
                    self.trust = entry['trust_level']
            self.c['trust_' + self.trust] += 1
            if inherited is None:
                self.c['discovery_settings_unknown'] += 1
            self.settings(inherited, conditional=False)
            self.settings(self.config, conditional=self.trust != 'trusted')
            if self.home_guidance is None:
                self.c['global_guidance_unverified'] += 1

    def settings(self, cfg, conditional):
        if not isinstance(cfg, dict):
            return
        if 'project_doc_fallback_filenames' in cfg:
            names, valid = simple_fallbacks(cfg['project_doc_fallback_filenames'])
            if not valid:
                self.c['unsupported_fallback_settings'] += 1
            if conditional:
                self.c['conditional_fallback_settings'] += 1
                self.fallbacks += [n for n in names if n not in self.fallbacks]
            else:
                self.fallbacks = names
        if 'project_doc_max_bytes' in cfg:
            limit = cfg['project_doc_max_bytes']
            if type(limit) is int and limit >= 0:
                if conditional:
                    self.c['conditional_size_settings'] += 1
                else:
                    self.limit = limit
            else:
                self.c['unsupported_size_settings'] += 1
        if 'project_root_markers' in cfg:
            self.c['configured_root_markers_unverified'] += 1
        if 'profiles' in cfg:
            self.c['profile_settings_unverified'] += 1

    def observe(self, path, raw):
        self.records[path] = hashlib.sha256(raw).digest()
        self.lengths[path] = len(raw)

    def read(self, path):
        if path in self.cached:
            return self.cached.pop(path)
        result = load_file(path, self.c, self.budget,
                           lambda raw: self.observe(path, raw))
        self.records.setdefault(path, b'')
        return result

    def blocked(self, path):
        self.records.setdefault(path, b'')

    def link(self, path, target):
        if self.c['target_checks'] >= MAX_TARGETS:
            self.c['target_check_cap'] += 1
            return
        self.c['target_checks'] += 1
        self.c['target_' + metadata_target(self.root, path.parent, target)] += 1

    def inspect(self, category, path, data):
        if category in ('guidance', 'skills', 'agents', 'prompts') and path.suffix.lower() == '.md':
            for match in LINK.finditer(data):
                self.link(path, match[1])
        if category == 'skills':
            header = re.match(r'^---\s*\n(.*?)\n---(?:\s*\n|$)', data, re.S)
            name = re.search(r'^name:\s*(\S.*?)\s*$', header[1], re.M) if header else None
            description = re.search(r'^description:\s*\S', header[1], re.M) if header else None
            if not name or not description or not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,63}', name[1]):
                self.c['skill_frontmatter_review'] += 1
            if name:
                self.skill_names.setdefault(name[1].strip(), []).append(self.records[path])
        if category in ('agents', 'requirements', 'config', 'rules', 'schedules') and path.suffix.lower() == '.toml':
            cfg = toml_data(data)
            if cfg is None:
                self.c['deep_invalid_toml'] += 1
            else:
                self.structured(category, path, cfg)
        if category == 'hooks' and path.suffix.lower() == '.json':
            try:
                value = json.loads(data)
            except (ValueError, RecursionError):
                self.c['invalid_hook_json'] += 1
            else:
                if not isinstance(value, dict) or not isinstance(value.get('hooks'), dict):
                    self.c['hook_shape_review'] += 1
                self.structured(category, path, value)
        if category in ('hooks', 'agents', 'config', 'requirements', 'rules', 'skills') and APPROVAL.search(data):
            self.c['approval_indicator_files'] += 1
        if category in ('agents', 'skills', 'rules') and path.suffix.lower() == '.md':
            if any(RISK.search(m[1]) for m in re.finditer(r'`{1,3}([^`]+)`{1,3}', data)):
                self.c['command_example_files_review'] += 1

    def structured(self, category, path, value):
        if not isinstance(value, (dict, list)):
            return
        if isinstance(value, dict):
            if category == 'schedules':
                self.c['local_timing_declared'] += int(bool(value.get('rrule') or value.get('schedule')))
                self.c['local_target_declared'] += int(any(value.get(k) for k in
                    ('thread_id', 'threadId', 'cwds', 'target_thread_id', 'conversation_id', 'cwd')))
            if category == 'agents':
                self.c['agent_instructions'] += int(bool(value.get('developer_instructions')))
                self.c['agent_model_overrides'] += int('model' in value or 'model_reasoning_effort' in value)
                self.c['agent_capability_overrides'] += int(any(k in value for k in ('tools','mcp_servers','sandbox_mode')))
            if category == 'config' and isinstance(value.get('agents'),dict):
                self.c['agent_limits_configured'] += int(any(k in value['agents'] for k in
                    ('max_threads','max_concurrent_threads_per_session','max_depth')))
            if category in ('config','hooks') and isinstance(value.get('hooks'),dict):
                for entries in value['hooks'].values():
                    if not isinstance(entries,list):
                        continue
                    for entry in entries:
                        group = entry.get('hooks') if isinstance(entry,dict) else None
                        if not isinstance(group,list):
                            continue
                        for hook in group:
                            if isinstance(hook,dict):
                                self.c['hook_command_count'] += int(hook.get('type')=='command')
                                self.c['hook_timeout_count'] += int('timeout' in hook)
        if category == 'config' and isinstance(value, dict):
            servers = value.get('mcp_servers', {})
            if isinstance(servers, dict):
                for server in servers.values():
                    if not isinstance(server, dict):
                        self.c['mcp_shape_review'] += 1
                    else:
                        local = isinstance(server.get('command'), str)
                        remote = isinstance(server.get('url'), str)
                        self.c['mcp_local_candidates'] += int(local)
                        self.c['mcp_remote_candidates'] += int(remote)
                        self.c['mcp_shape_review'] += int(local == remote)
                        self.c['mcp_auth_fields_present'] += int(any(
                            k in server for k in ('env', 'env_vars', 'bearer_token_env_var', 'http_headers', 'env_http_headers')))
        todo = [value]
        while todo:
            node = todo.pop()
            if isinstance(node, list):
                todo.extend(node)
            elif isinstance(node, dict):
                if category in ('config', 'agents', 'requirements') and (
                        node.get('approval_policy') == 'never' or node.get('sandbox_mode') == 'danger-full-access'):
                    self.c['permissive_config_review'] += 1
                for key, entry in node.items():
                    if key == 'config_file' and isinstance(entry, str):
                        self.link(path, entry)
                    if key in ('command', 'args') and category in ('hooks', 'config', 'agents'):
                        vals = entry if isinstance(entry, list) else [entry]
                        self.c['command_fields_review'] += int(any(
                            isinstance(x, str) and RISK.search(x) for x in vals))
                    if isinstance(entry, (list, dict)):
                        todo.append(entry)

    def directory(self, here, guides):
        if self.role == 'personal':
            return
        choices = [(n, v.strip() if v is not None else None)
                   for n in (*GUIDES, *self.fallbacks) if n in guides and
                   ((v := guides[n]) is None or v.strip())]
        if not choices:
            return
        name, selected = choices[0]
        if selected is None:
            self.c['uncertain_precedence_dirs'] += 1
            return
        self.chosen[here] = (selected, self.lengths.get(here / name, len(selected.encode('utf-8'))))
        self.c['deep_root_guidance' if here == self.root else 'conditional_guidance_dirs'] += 1
        self.c['fallback_guidance_candidates'] += int(name not in GUIDES)
        for _, shadow in choices[1:]:
            if shadow is None:
                self.c['unread_shadow_candidates'] += 1
            elif shadow == selected:
                self.c['identical_shadow_candidates'] += 1
            else:
                self.c['different_shadow_candidates'] += 1

    def finish(self):
        # Evaluate chain endpoints at observed guidance directories and the selected root.
        for directory in self.chosen.keys() | {self.root}:
            chain = [self.chosen[p] for p in reversed(directory.parents) if p in self.chosen]
            if directory in self.chosen:
                chain.append(self.chosen[directory])
            global_text = self.home_guidance[0] if self.role == 'project' and self.home_guidance else ''
            if not chain and not global_text:
                continue
            self.c['guidance_chain_endpoints'] += 1
            self.c['max_chain_files'] = max(self.c['max_chain_files'], len(chain))
            total = sum(size for _, size in chain)
            self.c['max_chain_bytes'] = max(self.c['max_chain_bytes'], total)
            if self.role == 'project':
                self.c['chain_over_configured_bytes'] += int(total > self.limit)
            texts = [s for s, _ in chain]
            if global_text:
                texts.insert(0, global_text)
                self.c['chains_with_observed_global_guidance'] += 1
            self.c['chains_with_duplicate_guidance'] += int(len(texts) != len(set(texts)))
            signs = set().union(*(rule_signs(s) for s in texts))
            self.c['chains_with_opposed_rule_candidates'] += int(
                any((action, not negated) in signs for action, negated in signs))
        self.c['duplicate_skill_name_candidates'] += sum(len(v) - 1 for v in self.skill_names.values())
        self.c['different_content_skill_name_candidates'] += sum(len(set(v)) > 1 for v in self.skill_names.values())
        digest = hashlib.sha256()
        for path, file_hash in sorted(self.records.items(), key=lambda pair: pair[0].relative_to(self.root).as_posix()):
            name = path.relative_to(self.root).as_posix().encode('utf-8', 'surrogatepass')
            digest.update(len(name).to_bytes(8, 'big'))
            digest.update(name)
            digest.update(b'\x01' + file_hash if file_hash else b'\x00')
        incomplete = any(self.c[k] for k in (
            'capped', 'depth_cap', 'links_or_offline', 'read_errors', 'skipped_file', 'deep_config_inaccessible'))
        return {'fingerprint': digest.hexdigest(), 'fingerprint_files': len(self.records),
                'fingerprint_complete': not incomplete}


def inventory(values, *, home=None, personal=None):
    if (type(values) is not dict or set(values) not in ({'global', 'roots'}, {'global', 'roots', 'deep'})
            or type(values['global']) is not bool or type(values.get('deep', False)) is not bool):
        raise ValueError()
    deep = values.get('deep', False)
    roots = values['roots']
    if type(roots) is not list or len(roots) > 100 or not (values['global'] or roots):
        raise ValueError()
    requests = [('project', p) for p in roots]
    if values['global']:
        personal = personal or Path.home() / '.agents' / 'skills'
        home = home or os.getenv('CODEX_HOME') or Path.home() / '.codex'
        requests = [('home', str(home)), ('personal', str(personal))] + requests
    seen, digests, result = {}, {}, []
    inherited, home_guidance = None, None
    skill_groups = {}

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
        detail = DeepRoot(root, role, c, budget, inherited, home_guidance) if deep else None
        if deep and role == 'home':
            inherited = detail.config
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
                    # Bounded deterministic enumeration in deep mode.
                    entries = items
                    if deep:
                        import itertools
                        entries = sorted(itertools.islice(items, MAX_ENTRIES - c['entries'] + 1), key=lambda i: i.name)
                    for item in entries:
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
                            if deep:
                                detail.blocked(p)
                                names = (*GUIDES, *detail.fallbacks)
                                candidate = next((k for k in names if os.path.normcase(k) ==
                                                  os.path.normcase(item.name)), None)
                                if candidate and role != 'personal' and (role != 'home' or at_root):
                                    guides[candidate] = None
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
                        names = (*GUIDES, *detail.fallbacks) if deep else GUIDES
                        guide = next((k for k in names if os.path.normcase(k) == os.path.normcase(item.name)), None)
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
                        data = detail.read(p) if deep else load_file(p, c, budget)
                        if data is None:
                            if guide:
                                guides[guide] = None
                            continue
                        if category == 'config':
                            config(data, c)
                        if deep:
                            detail.inspect(category, p, data)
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
            if deep:
                detail.directory(here, guides)
            if guides:
                names = (*GUIDES, *detail.fallbacks) if deep else GUIDES
                available = [v for k in names if k in guides and (v := guides[k]) != '' and (v is None or v.strip())]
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
        if deep:
            row['deep'] = detail.finish()
            if role == 'home':
                home_guidance = detail.chosen.get(root)
                if home_guidance is None and row['deep']['fingerprint_complete']:
                    home_guidance = ('', 0)
            for name, hashes in detail.skill_names.items():
                skill_groups.setdefault(name, {})[ordinal] = hashes
    output = {'sources': result, 'matching_guidance_groups': sorted(
        sorted(group) for group in digests.values() if len(group) > 1),
        'nested_root_pairs': [[a,b] for p,a in seen.items() for q,b in seen.items() if p in q.parents]}
    if deep:
        output['duplicate_skill_name_groups'] = sorted(
            sorted(group) for group in skill_groups.values() if len(group) > 1)
        output['different_content_skill_name_groups'] = sorted(
            sorted(group) for group in skill_groups.values() if len(group) > 1 and
            len({h for hashes in group.values() for h in hashes}) > 1)
    return output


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
