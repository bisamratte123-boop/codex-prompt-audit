"""Bounded deep-inventory checks using synthetic, offline fixtures."""
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent
SCRIPT = BASE.parent / 'skills' / 'prompt-audit' / 'scripts' / 'inventory.py'
SPEC = importlib.util.spec_from_file_location('inventory', SCRIPT)
inv = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(inv)


class DeepInventory(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=BASE)
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.root = self.base / 'project-fixture'
        self.root.mkdir()
        self.home = self.base / 'fixture-home'
        self.home.mkdir()
        self.personal = self.base / 'fixture-personal'
        self.personal.mkdir()

    def put(self, root, rel, data):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, bytes):
            path.write_bytes(data)
        else:
            path.write_text(data, encoding='utf-8')
        return path

    def scan(self, *roots, global_scope=False, deep=True):
        data = {'global': global_scope, 'roots': [str(r) for r in (roots or [self.root])]}
        if deep is not None:
            data['deep'] = deep
        result = inv.inventory(data, home=self.home, personal=self.personal)
        output = json.dumps(result)
        for marker in ('fixture', 'never-run-command', 'https://example.test', 'SECRET-MARKER'):
            self.assertNotIn(marker, output)
        return result

    def test_legacy_default_unchanged(self):
        self.put(self.root, 'AGENTS.md', 'Always read the checklist.')
        self.assertEqual(self.scan(deep=False), self.scan(deep=None))
        self.assertNotIn('deep', self.scan(deep=None)['sources'][0])
        with self.assertRaises(ValueError):
            self.scan(deep='yes')

    def test_precedence_fallback_size_and_trust(self):
        self.put(self.home, 'config.toml',
                 'project_doc_max_bytes=45\nproject_doc_fallback_filenames=["TEAM.md"]\n'
                 '[projects.' + json.dumps(str(self.root)) + ']\ntrust_level="trusted"\n')
        self.put(self.home, 'AGENTS.md', 'Never deploy the fixture.')
        self.put(self.root, 'TEAM.md', 'Always deploy the fixture.')
        self.put(self.root, 'src/AGENTS.override.md', '   ')
        self.put(self.root, 'src/AGENTS.md', 'Always deploy the fixture.')
        self.put(self.root, 'src/TEAM.md', 'Always deploy the fixture.')
        self.put(self.root, 'src/sub/AGENTS.override.md', 'Never deploy the fixture.')
        self.put(self.root, 'src/sub/AGENTS.md', 'Other policy.')
        rows = self.scan(global_scope=True)['sources']
        c = rows[2]['counts']
        self.assertEqual(c['trust_trusted'], 1)
        self.assertEqual(c['deep_root_guidance'], 1)
        self.assertEqual(c['conditional_guidance_dirs'], 2)
        self.assertEqual(c['fallback_guidance_candidates'], 1)
        self.assertEqual(c['identical_shadow_candidates'], 1)
        self.assertEqual(c['different_shadow_candidates'], 1)
        self.assertEqual(c['max_chain_files'], 3)
        self.assertEqual(c['chain_over_configured_bytes'], 2)
        self.assertEqual(c['chains_with_observed_global_guidance'], 3)
        self.assertEqual(c['chains_with_opposed_rule_candidates'], 3)
        self.assertEqual(c['chains_with_duplicate_guidance'], 2)

    def test_fallback_configuration_uncertainty(self):
        self.put(self.root, '.codex/config.toml',
                 'project_doc_fallback_filenames=["TEAM.md","../outside.md","credentials.md"]\n'
                 'project_doc_max_bytes=4\n')
        self.put(self.root, 'TEAM.md', 'read guidance')
        self.put(self.root, 'credentials.md', 'SECRET-MARKER')
        c = self.scan()['sources'][0]['counts']
        self.assertEqual(c['conditional_fallback_settings'], 1)
        self.assertEqual(c['unsupported_fallback_settings'], 1)
        self.assertEqual(c['conditional_size_settings'], 1)
        self.assertEqual(c['trust_unknown'], 1)
        self.assertEqual(c['discovery_settings_unknown'], 1)
        self.assertEqual(c['guidance'], 1)

    def test_links_syntax_and_risk(self):
        self.put(self.root, 'AGENTS.md',
                 '[exists](ordinary.txt) [missing](gone.txt) [private](private/notes.md) '
                 '[out](../outside.txt) [web](https://example.test/fixture) [anchor](#fixture) [root](.)')
        target = self.put(self.root, 'ordinary.txt', 'SECRET-MARKER')
        self.put(self.root, '.codex/agents/one.toml', 'model="fixture"\nconfig_file="gone.toml"')
        self.put(self.root, '.codex/agents/bad.toml', '[fixture')
        self.put(self.root, '.codex/hooks.json',
                 '{"hooks":{"PreToolUse":[{"hooks":[{"command":"pwsh never-run-command"}]}]}}')
        self.put(self.root, '.codex/config.toml',
                 'approval_policy="never"\n[mcp_servers.one]\ncommand="npx"\n'
                 '[mcp_servers.two]\nurl="https://example.test/fixture"\n'
                 'bearer_token_env_var="SECRET-MARKER"\n')
        self.put(self.root, '.agents/skills/one/SKILL.md', '---\nname: fixture\ndescription: sample\n---\n')
        self.put(self.root, '.agents/skills/two/SKILL.md', 'bad header')
        result = self.scan()['sources'][0]
        c = result['counts']
        self.assertEqual(c['target_exists'], 2)
        self.assertEqual(c['target_missing'], 2)
        self.assertEqual(c['target_blocked'], 2)
        self.assertEqual(c['target_external'], 1)
        self.assertEqual(c['target_anchor_unknown'], 1)
        self.assertEqual(c['deep_invalid_toml'], 1)
        self.assertEqual(c['command_fields_review'], 2)
        self.assertEqual(c['permissive_config_review'], 1)
        self.assertEqual(c['mcp_local_candidates'], 1)
        self.assertEqual(c['mcp_remote_candidates'], 1)
        self.assertEqual(c['mcp_auth_fields_present'], 1)
        self.assertEqual(c['skill_frontmatter_review'], 1)
        target.write_text('different private contents', encoding='utf-8')
        self.assertEqual(result['deep']['fingerprint'], self.scan()['sources'][0]['deep']['fingerprint'])
        self.put(self.root, '.codex/hooks.json', '{broken')
        self.assertEqual(self.scan()['sources'][0]['counts']['invalid_hook_json'], 1)

    def test_fingerprint_and_cross_root_skills(self):
        first = self.put(self.root, '.agents/skills/alpha/SKILL.md',
                         b'---\nname: fixture\ndescription: sample\n---\n')
        self.put(self.root, 'AGENTS.md', b'guide\r\n')
        second = self.base / 'other-root'
        shutil.copytree(self.root, second)
        result = self.scan(self.root, second)
        rows = result['sources']
        a, b = [r['deep'] for r in rows]
        self.assertEqual(a, b)
        self.assertTrue(a['fingerprint_complete'])
        self.assertRegex(a['fingerprint'], '^[a-f0-9]{64}$')
        self.assertEqual(result['duplicate_skill_name_groups'], [[0, 1]])
        self.assertEqual(result['different_content_skill_name_groups'], [])
        first.write_bytes(first.read_bytes() + b'\n')
        result = self.scan(self.root, second)
        self.assertEqual(result['different_content_skill_name_groups'], [[0, 1]])
        self.assertNotEqual(result['sources'][0]['deep']['fingerprint'], a['fingerprint'])
        first.write_bytes(first.read_bytes()[:-1])
        self.assertEqual(self.scan()['sources'][0]['deep']['fingerprint'], a['fingerprint'])
        first.rename(first.with_name('unused.md'))
        self.assertNotEqual(self.scan()['sources'][0]['deep']['fingerprint'], a['fingerprint'])

    def test_incomplete_and_bad_encoding(self):
        path = self.put(self.root, 'AGENTS.md', b'\xff')
        result = self.scan()['sources'][0]
        self.assertFalse(result['deep']['fingerprint_complete'])
        self.assertEqual(result['deep']['fingerprint_files'], 1)
        path.write_bytes(b'\xfe')
        self.assertNotEqual(self.scan()['sources'][0]['deep']['fingerprint'], result['deep']['fingerprint'])
        path.write_bytes(b'a' * (inv.MAX_FILE + 1))
        result = self.scan()['sources'][0]
        self.assertFalse(result['deep']['fingerprint_complete'])
        self.assertEqual(result['counts']['skipped_file'], 1)


if __name__ == '__main__':
    unittest.main(verbosity=1)
