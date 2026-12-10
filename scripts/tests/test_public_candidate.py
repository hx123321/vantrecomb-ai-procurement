import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("candidate", ROOT / "scripts/package_public_candidate.py")
candidate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(candidate)


def snapshot(directory):
    return {str(p.relative_to(directory)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in directory.rglob('*') if p.is_file()}


class PublicCandidateTests(unittest.TestCase):
    def test_reproducible_and_private_inputs_unchanged(self):
        private = [ROOT / 'plugins/vantrecomb-procurement-plugin', ROOT / 'overlays/vantrecomb-test']
        before = [snapshot(p) for p in private]
        with tempfile.TemporaryDirectory() as directory:
            a, b = Path(directory) / 'a.zip', Path(directory) / 'b.zip'
            candidate.build(a)
            candidate.build(b)
            self.assertEqual(a.read_bytes(), b.read_bytes())
            with zipfile.ZipFile(a) as archive:
                self.assertEqual(set(archive.namelist()), {candidate.PREFIX + p for p in candidate.FILES})
                self.assertEqual({n[len(candidate.PREFIX):]: archive.read(n) for n in archive.namelist()}, candidate.collect())
        self.assertEqual(before, [snapshot(p) for p in private])

    def test_release_validation_fails_for_unknowns(self):
        errors = candidate.validate(candidate.collect())
        self.assertIn('release version is undecided', errors)
        self.assertIn('verified MCP declaration and authentication contract are missing', errors)

    def test_arbitrary_connection_field_cannot_clear_gate(self):
        files = candidate.collect()
        manifest = json.loads(files['plugin.json'])
        manifest['mcpServers'] = {'unverified': {}}
        files['plugin.json'] = json.dumps(manifest).encode()
        self.assertIn('verified MCP declaration and authentication contract are missing', candidate.validate(files))

    def test_private_content_and_extra_paths_rejected(self):
        files = candidate.collect()
        files['apps/.app.json'] = b'{"id":"asdk_app_private123"}'
        errors = candidate.validate(files)
        self.assertTrue(any('unexpected' in e for e in errors))
        self.assertTrue(any('forbidden path' in e for e in errors))
        self.assertTrue(any('private binding' in e for e in errors))
        manifest = json.loads(files['plugin.json'])
        manifest['extensions'] = {'com.openai': {'apps': './.app.json'}}
        files['plugin.json'] = json.dumps(manifest).encode()
        self.assertIn('private app binding is forbidden', candidate.validate(files))

    def test_symlink_input_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'source'
            source.mkdir()
            (source / 'plugin.json').symlink_to(ROOT / 'plugins/vantrecomb-procurement-plugin/plugin.json')
            with self.assertRaises(ValueError):
                candidate.collect(source)


if __name__ == '__main__':
    unittest.main()
