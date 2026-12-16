#!/usr/bin/env python3
"""Bind pinned cargo-audit signals to selected dependency graphs; no vulnerability verdict."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from run import TARGETS, identity
from importlib.util import spec_from_file_location, module_from_spec

ROOT = Path(__file__).resolve().parents[2]
spec = spec_from_file_location('inventory', ROOT / 'experiments/dtg-engineering-inventory/collect.py')
inventory = module_from_spec(spec)
spec.loader.exec_module(inventory)
PACKAGE = re.compile(r'^([^\s]+) v([^\s]+)(?: .*)?$')


def graph(path):
    packages = set()
    for line in path.read_text().splitlines():
        match = PACKAGE.fullmatch(line)
        if not match:
            raise ValueError('unrecognized dependency graph line')
        packages.add((match[1], match[2]))
    if not packages:
        raise ValueError('empty dependency graph')
    return packages


def signals(doc):
    if not isinstance(doc, dict) or not isinstance(doc.get('vulnerabilities'), dict):
        raise ValueError('unrecognized cargo-audit report')
    found = []
    for category, entries in [('vulnerability', doc['vulnerabilities'].get('list'))]:
        if not isinstance(entries, list): raise ValueError('unrecognized vulnerability list')
        if doc['vulnerabilities'].get('count') != len(entries) or doc['vulnerabilities'].get('found') != bool(entries):
            raise ValueError('vulnerability summary differs from list')
        found.extend((category, item) for item in entries)
    warnings = doc.get('warnings')
    if not isinstance(warnings, dict): raise ValueError('unrecognized warning set')
    for category, entries in warnings.items():
        if category not in ('unmaintained', 'unsound', 'yanked'):
            raise ValueError('unrecognized warning category')
        if not isinstance(entries, list): raise ValueError('unrecognized warning list')
        found.extend((category, item) for item in entries)
    result = []
    for category, item in found:
        if not isinstance(item, dict): raise ValueError('unrecognized signal')
        pkg = item.get('package')
        advisory = item.get('advisory')
        if not isinstance(pkg, dict) or not isinstance(pkg.get('name'), str) or not isinstance(pkg.get('version'), str):
            raise ValueError('signal missing package identity')
        # Yanked warnings may have no advisory ID. Keep their package and category.
        identifier = advisory.get('id') if isinstance(advisory, dict) else None
        if (category != 'yanked' and not isinstance(identifier, str)) or (identifier is not None and not isinstance(identifier, str)):
            raise ValueError('missing or invalid advisory ID')
        result.append({'category': category, 'advisory_id': identifier,
                       'package': pkg['name'], 'version': pkg['version']})
    return result


def assess(report, profiles):
    rows = []
    for signal in signals(report):
        membership = {name: ('in-graph' if (signal['package'], signal['version']) in members else 'outside-graph')
                      for name, members in profiles.items()}
        rows.append({**signal, 'selected_graphs': membership,
                     'applicability': 'unresolved',
                     'reason': 'Dependency graph membership alone does not establish vulnerable API use or exploitability.'})
    return sorted(rows, key=lambda row: (row['package'], row['version'], row['category'], row['advisory_id'] or ''))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', choices=TARGETS, required=True)
    parser.add_argument('--checkout', type=Path, required=True)
    parser.add_argument('--database', type=Path, required=True)
    parser.add_argument('--audit', type=Path, required=True)
    parser.add_argument('--graph', action='append', nargs=2, metavar=('PROFILE', 'PATH'), required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    repository, lock_hash = TARGETS[args.target]
    checkout = args.checkout.resolve()
    identity(checkout, repository, inventory.PINS[repository], lock_hash)
    database_head = subprocess.check_output(['git', '-C', str(args.database), 'rev-parse', 'HEAD'], text=True).strip()
    if database_head != '7720381ba9643c278c87f0a39c94c5e129d1522d':
        raise ValueError('advisory database revision mismatch')
    profiles = {name: graph(Path(path)) for name, path in args.graph}
    if len(profiles) != len(args.graph) or set(profiles) != ({'no-default', 'all-features'} if args.target == 'credentials' else {'vta-rest'}):
        raise ValueError('missing or duplicate selected graph')
    raw = args.audit.read_bytes()
    rows = assess(json.loads(raw), profiles)
    expected = 1 if args.target == 'credentials' else 19
    if sum(row['category'] == 'vulnerability' for row in rows) != expected:
        raise ValueError('signal count differs from frozen scan; investigate before comparison')
    identity(checkout, repository, inventory.PINS[repository], lock_hash)
    result = {'scope': 'pinned graph membership; applicability unresolved',
              'subject': {'repository': repository, 'revision': inventory.PINS[repository], 'lock_sha256': lock_hash},
              'database_revision': database_head, 'audit_sha256': hashlib.sha256(raw).hexdigest(),
              'graphs': {name: {'sha256': hashlib.sha256(Path(path).read_bytes()).hexdigest(), 'package_count': len(profiles[name])}
                         for name, path in args.graph},
              'signals': rows}
    args.output.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    try: main()
    except (ValueError, OSError, subprocess.SubprocessError, json.JSONDecodeError) as exc: sys.exit(str(exc))
