import copy
import importlib.util
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
spec = importlib.util.spec_from_file_location('release', ROOT / 'scripts/package_public_release.py')
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


def chunk(kind, data):
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)


def image():
    raw = (b'\0' + b'\0\0\0\xff' * 48) * 48
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 48, 48, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b'')


def fixture():
    positive = {'description':'Synthetic case', 'prompt':'Synthetic prompt', 'tools_triggered':'synthetic_tool', 'expected_behavior':'Synthetic result'}
    negative = {'description':'Synthetic rejection', 'prompt':'Synthetic forbidden prompt'}
    interface = {'displayName':'Synthetic', 'shortDescription':'Synthetic', 'longDescription':'Synthetic only', 'developerName':'Synthetic', 'category':'Productivity', 'logo':'./assets/logo.png', 'composerIcon':'./assets/composerIcon.png'}
    for k in ('websiteURL', 'supportURL', 'privacyPolicyURL', 'termsOfServiceURL'): interface[k] = 'https://synthetic.invalid/' + k
    return {'manifest': {'$schema': release.SCHEMA + 'plugin.schema.json', 'name':'vantrecomb-procurement-plugin', 'version':'1.2.3-rc.1', 'description':'Synthetic', 'author':{'name':'Synthetic'}, 'extensions':{'com.openai': {'interface':interface, 'review':{'test_cases':{'positive':[positive.copy() for _ in range(5)], 'negative':[negative.copy() for _ in range(3)]}, 'demo_recording_url':'https://synthetic.invalid/video', 'commerce':False, 'commerce_description':'Synthetic only'}, 'publication':{'countries':['US'], 'release_notes':'Synthetic', 'translations':{'zh-CN':{'subtitle':'示例', 'description':'合成数据'}}}}}}, 'mcp':{'$schema':release.SCHEMA + 'mcp.schema.json', 'mcpServers':{'procurement':{'type':'streamable-http', 'url':'https://synthetic.invalid/mcp', 'extensions':{'com.openai':{'auth':{'type':'oauth', 'authorizationUrl':'https://synthetic.invalid/authorize', 'tokenUrl':'https://synthetic.invalid/token', 'registrationUrl':'https://synthetic.invalid/register', 'client':{'mode':'dcr'}}}}}}}, 'assets':{'logo':'icon.png','composerIcon':'icon.png'}, 'evidence':{k:'https://synthetic.invalid/evidence/' + k for k in release.REQUIRED_EVIDENCE}}


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        (self.base / 'icon.png').write_bytes(image())
        self.config = fixture()

    def validate(self, config=None):
        return release.validate(config or self.config, self.base, offline=True)

    def test_complete_synthetic_offline_build_is_reproducible(self):
        files = self.validate()
        a, b = self.base / 'a.zip', self.base / 'b.zip'
        release.write(files, a)
        release.write(files, b)
        self.assertEqual(a.read_bytes(), b.read_bytes())
        with zipfile.ZipFile(a) as z:
            self.assertEqual(set(z.namelist()), {release.PREFIX + p for p in files})
            self.assertEqual(json.loads(z.read(release.PREFIX + 'mcp.json')), self.config['mcp'])
        with self.assertRaises(ValueError): release.validate(self.config, self.base)

    def test_oauth_modes(self):
        auth = self.config['mcp']['mcpServers']['procurement']['extensions']['com.openai']['auth']
        for client in ({'mode':'cimd'}, {'mode':'provided','clientId':'synthetic-client','tokenEndpointAuthMethod':'none'}):
            auth.pop('registrationUrl', None)
            auth['client'] = client
            self.validate()
        auth['client'] = {'mode':'dcr'}
        with self.assertRaises(ValueError): self.validate()

    def test_missing_or_unsafe_input_is_rejected(self):
        mutations = [lambda c: c['manifest'].__setitem__('version', ''), lambda c: c['evidence'].pop('publisher_identity'), lambda c: c['mcp']['mcpServers']['procurement'].__setitem__('url','https://test.synthetic.invalid/mcp'), lambda c: c['mcp']['mcpServers']['procurement'].__setitem__('headers', {'Authorization':'Bearer secret'}), lambda c: c['manifest']['extensions']['com.openai'].__setitem__('apps','./.app.json'), lambda c: c['mcp']['mcpServers']['procurement']['extensions']['com.openai']['auth']['client'].__setitem__('clientSecret','secret'), lambda c: c['manifest']['extensions']['com.openai']['review']['test_cases']['positive'].pop(), lambda c: c['manifest']['extensions']['com.openai']['interface'].__setitem__('developerName','asdk_app_123abc')]
        for mutate in mutations:
            data = copy.deepcopy(self.config)
            mutate(data)
            with self.subTest(mutate=mutate), self.assertRaises(ValueError): self.validate(data)

    def test_cli_blocks_output_even_after_local_preflight(self):
        source, output = self.base / 'input.json', self.base / 'release.zip'
        source.write_text('{}')
        with patch.object(sys, 'argv', ['package_public_release.py', '--input', str(source), '--output', str(output)]), patch.object(release, 'validate', return_value={'plugin.json': b'{}'}):
            with self.assertRaises(SystemExit) as result:
                release.main()
        self.assertEqual(result.exception.code, 2)
        self.assertFalse(output.exists())

    def test_bad_image_rejected(self):
        (self.base / 'icon.png').write_bytes(b'not an image')
        with self.assertRaises(ValueError): self.validate()


if __name__ == '__main__': unittest.main()
