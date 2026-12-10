#!/usr/bin/env python3
"""Offline preflight and build of a Codex-format public plugin from explicit inputs.

A successful preflight is not proof of ownership, deployment, authorization or review.
"""
import argparse
import json
import ipaddress
from pathlib import Path
import re
import struct
from urllib.parse import urlsplit
import zipfile
import zlib

from package_public_candidate import ROOT, PREFIX, collect

SEMVER = re.compile(r'^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-((?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*)(?:\.(?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*))*))?(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$')
REQUIRED_EVIDENCE = ('endpoint_ownership', 'authentication_contract', 'deployed_tool_scope', 'publisher_identity', 'policies', 'review_account', 'host_runs', 'video', 'region_and_commerce')


def need(condition, message):
    if not condition:
        raise ValueError(message)


def keys(obj, required, optional=()):
    need(isinstance(obj, dict) and set(required) <= set(obj) and set(obj) <= set(required) | set(optional), 'missing or unexpected fields: ' + ', '.join(required))


def string(value, label, limit=4000):
    need(isinstance(value, str) and bool(value.strip()) and len(value) <= limit and not any(ord(c) < 32 and c != '\n' for c in value), 'invalid ' + label)


def url(value, label, offline=False):
    string(value, label, 1024)
    p = urlsplit(value)
    need(p.scheme == 'https' and p.hostname and not p.username and not p.password and not p.fragment and not p.query, 'invalid HTTPS URL: ' + label)
    host = p.hostname.lower()
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        address = None
    need(address is None or address.is_global, 'non-public IP address: ' + label)
    need(not re.search(r'(^|[./\-_])(test|testing|staging|dev|localhost|internal)([./\-_]|$)', host + p.path.lower()), 'TEST/nonproduction URL: ' + label)
    if not offline:
        need(not (host.endswith(('.invalid', '.example', '.test', '.localhost')) or host in ('example.com', 'example.org', 'example.net')), 'synthetic URL: ' + label)


def png(data):
    need(len(data) <= 5 * 1024 * 1024 and data.startswith(b'\x89PNG\r\n\x1a\n'), 'icon must be PNG, at most 5 MiB')
    pos, chunks, idat, width, height = 8, [], b'', 0, 0
    while pos + 12 <= len(data):
        n = struct.unpack('>I', data[pos:pos+4])[0]
        end = pos + 12 + n
        need(end <= len(data), 'truncated PNG')
        kind, payload = data[pos+4:pos+8], data[pos+8:pos+8+n]
        need(zlib.crc32(kind + payload) & 0xffffffff == struct.unpack('>I', data[pos+8+n:end])[0], 'PNG CRC error')
        chunks.append(kind)
        if kind == b'IHDR':
            need(len(chunks) == 1 and len(payload) == 13, 'invalid PNG IHDR')
            width, height = struct.unpack('>II', payload[:8])
            need(payload[8:] == bytes((8, 6, 0, 0, 0)), 'PNG must be non-interlaced 8-bit RGBA')
        if kind == b'IDAT': idat += payload
        pos = end
        if kind == b'IEND': break
    need(chunks and chunks[-1] == b'IEND' and pos == len(data) and idat and width == height and 48 <= width <= 4096, 'invalid PNG dimensions or chunks')
    # Limit decompression independently of compressed size.
    dec = zlib.decompressobj()
    try:
        pixels = dec.decompress(idat, 128 * 1024 * 1024 + 1)
    except zlib.error as exc:
        raise ValueError('invalid PNG image data') from exc
    need(dec.eof and not dec.unconsumed_tail and not dec.unused_data and len(pixels) == height * (1 + 4 * width), 'invalid or oversized PNG image data')
    need(all(pixels[row * (1 + 4 * width)] <= 4 for row in range(height)), 'invalid PNG row filter')


def validate(config, base, offline=False):
    keys(config, ('manifest', 'mcp', 'assets', 'evidence'))
    m, connection = config['manifest'], config['mcp']
    keys(m, ('name', 'version', 'description', 'author', 'skills', 'mcpServers', 'interface', 'extensions'))
    need(m['skills'] == './skills' and m['mcpServers'] == './.mcp.json', 'invalid component declarations')
    need(m['name'] == 'vantrecomb-procurement-plugin', 'unexpected plugin identity')
    need(isinstance(m['version'], str) and SEMVER.fullmatch(m['version']), 'invalid SemVer')
    string(m['description'], 'description')
    keys(m['author'], ('name',))
    string(m['author']['name'], 'author.name', 120)
    keys(m['extensions'], ('com.openai',))
    ext = m['extensions']['com.openai']
    keys(ext, ('review', 'publication'))
    interface = m['interface']
    keys(interface, ('displayName', 'shortDescription', 'longDescription', 'developerName', 'category', 'capabilities', 'websiteURL', 'supportURL', 'privacyPolicyURL', 'termsOfServiceURL', 'logo', 'composerIcon'), ('defaultPrompt',))
    for field, limit in [('displayName',30), ('shortDescription',30), ('longDescription',4000), ('developerName',80), ('category',80)]: string(interface[field], field, limit)
    capabilities = interface['capabilities']
    need(isinstance(capabilities, list) and len(capabilities) <= 20, 'invalid capabilities')
    for capability in capabilities: string(capability, 'capability', 120)
    for field in ('websiteURL', 'supportURL', 'privacyPolicyURL', 'termsOfServiceURL'): url(interface[field], field, offline)
    prompts = interface.get('defaultPrompt', [])
    need(isinstance(prompts, list) and len(prompts) <= 3 and len(set(prompts)) == len(prompts), 'invalid defaultPrompt')
    for prompt in prompts: string(prompt, 'defaultPrompt', 128)
    review = ext['review']
    keys(review, ('test_cases', 'demo_recording_url', 'commerce', 'commerce_description'))
    need(type(review['commerce']) is bool, 'commerce must be boolean')
    string(review['commerce_description'], 'commerce description')
    url(review['demo_recording_url'], 'demo recording', offline)
    keys(review['test_cases'], ('positive', 'negative'))
    for polarity, count in [('positive', 5), ('negative', 3)]:
        cases = review['test_cases'][polarity]
        need(isinstance(cases, list) and len(cases) == count, 'wrong number of ' + polarity + ' cases')
        for case in cases:
            keys(case, ('description', 'prompt', 'tools_triggered', 'expected_behavior') if polarity == 'positive' else ('description', 'prompt'))
            for k, v in case.items(): string(v, polarity + ' ' + k)
    pub = ext['publication']
    keys(pub, ('countries', 'release_notes'), ('translations',))
    need(isinstance(pub['countries'], list) and pub['countries'] and len(set(pub['countries'])) == len(pub['countries']) and all(isinstance(c, str) and re.fullmatch('[A-Z]{2}', c) for c in pub['countries']), 'countries require explicit two-letter codes')
    string(pub['release_notes'], 'release notes')
    if 'translations' in pub:
        need(isinstance(pub['translations'], dict), 'invalid translations')
        for locale, translation in pub['translations'].items():
            string(locale, 'locale', 35)
            keys(translation, (), ('subtitle', 'description'))
            need(bool(translation), 'empty translation')
            for field, value in translation.items(): string(value, field, 30 if field == 'subtitle' else 4000)
    keys(connection, ('mcpServers',))
    servers = connection['mcpServers']
    need(isinstance(servers, dict) and len(servers) == 1, 'exactly one MCP server required')
    name, server = next(iter(servers.items()))
    need(re.fullmatch('[a-z][a-z0-9_-]*', name) and not re.search('test|staging|private', name, re.I), 'invalid server name')
    keys(server, ('url', 'extensions'))
    url(server['url'], 'MCP server', offline)
    keys(server['extensions'], ('com.openai',))
    keys(server['extensions']['com.openai'], ('auth',))
    auth = server['extensions']['com.openai']['auth']
    keys(auth, ('type', 'authorizationUrl', 'tokenUrl', 'client'), ('registrationUrl',))
    need(auth['type'] in ('oauth', 'mixed'), 'protected server requires OAuth')
    url(auth['authorizationUrl'], 'authorization', offline)
    url(auth['tokenUrl'], 'token', offline)
    client = auth['client']
    need(isinstance(client, dict), 'invalid OAuth client')
    mode = client.get('mode')
    if mode == 'dcr':
        keys(client, ('mode',))
        need('registrationUrl' in auth, 'DCR requires registrationUrl')
        url(auth['registrationUrl'], 'registration', offline)
    elif mode == 'cimd':
        keys(client, ('mode',))
        need('registrationUrl' not in auth, 'unexpected registrationUrl')
    elif mode == 'provided':
        keys(client, ('mode', 'clientId'), ('tokenEndpointAuthMethod',))
        string(client['clientId'], 'clientId', 512)
        if 'tokenEndpointAuthMethod' in client:
            need(client['tokenEndpointAuthMethod'] in ('none', 'client_secret_basic', 'client_secret_post', 'private_key_jwt'), 'unsupported token authentication method')
        need('registrationUrl' not in auth, 'unexpected registrationUrl')
    else: raise ValueError('unsupported OAuth client mode')
    evidence = config['evidence']
    keys(evidence, REQUIRED_EVIDENCE)
    for key in REQUIRED_EVIDENCE: url(evidence[key], 'evidence ' + key, offline)
    # No evidence URLs are packaged: they document approvals separately.
    assets = config['assets']
    keys(assets, ('logo', 'composerIcon'))
    files = {'.codex-plugin/plugin.json': (json.dumps(m, ensure_ascii=False, indent=2) + '\n').encode(), '.mcp.json': (json.dumps(connection, ensure_ascii=False, indent=2) + '\n').encode()}
    for key in ('logo', 'composerIcon'):
        need(interface[key] == './assets/' + key + '.png', 'invalid asset path')
        path = base / assets[key]
        need(isinstance(assets[key], str) and not path.is_symlink() and path.is_file(), 'invalid asset input')
        data = path.read_bytes()
        png(data)
        files['assets/' + key + '.png'] = data
    files['skills/vantrecomb-ai-procurement/SKILL.md'] = collect()['skills/vantrecomb-ai-procurement/SKILL.md']
    raw = b'\n'.join(files.values())
    need(not re.search(rb'asdk_app_[A-Za-z0-9]+|-----BEGIN [A-Z ]*PRIVATE KEY-----|sk-proj-[A-Za-z0-9_-]+|Bearer\s+[A-Za-z0-9._-]+', raw, re.I), 'private binding or credential detected')
    return files


def write(files, output):
    output = output.resolve()
    need(not output.is_relative_to(ROOT.resolve()), 'output must be outside repository')
    with zipfile.ZipFile(output, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path, data in sorted(files.items()):
            info = zipfile.ZipInfo(PREFIX + path, (1980, 1, 1, 0, 0, 0))
            info.compress_type, info.create_system, info.external_attr = zipfile.ZIP_DEFLATED, 3, 0o100644 << 16
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(output) as archive:
        expected = {PREFIX + name: data for name, data in files.items()}
        need(len(archive.namelist()) == len(expected) and set(archive.namelist()) == set(expected), 'archive member mismatch')
        need(all(archive.read(name) == data for name, data in expected.items()), 'archive contents mismatch')
        need(archive.testzip() is None, 'archive integrity failure')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input', required=True, type=Path, help='explicit reviewed JSON; no credentials')
    p.add_argument('--output', type=Path, help='new preflighted ZIP outside repository')
    args = p.parse_args()
    try:
        files = validate(json.loads(args.input.read_text(encoding='utf-8')), args.input.parent)
        print('Local structural preflight passed. Evidence, server access and platform checks still require independent verification.')
        if args.output:
            write(files, args.output)
            print('Codex candidate ZIP:', args.output)
    except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
        p.exit(2, 'BLOCKED: ' + str(exc) + '\n')


if __name__ == '__main__': main()
