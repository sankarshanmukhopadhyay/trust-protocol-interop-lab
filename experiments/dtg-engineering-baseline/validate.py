#!/usr/bin/env python3
"""Validate local invariant contracts; source judgment is not automated assurance."""
import argparse
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent


def validate(doc):
    errors, seen = [], set()
    for row in doc.get('invariants', []):
        name = row.get('id')
        if not isinstance(name, str) or not re.fullmatch(r'ENG-[A-Z]+-\d{3}', name) or name in seen:
            errors.append(f'invalid/duplicate invariant: {name}')
        seen.add(name)
        source = row.get('source', {})
        if not all(source.get(k) for k in ('repository', 'revision', 'path')) or not re.fullmatch(r'[a-f0-9]{40}', source.get('revision', '')):
            errors.append(f'{name}: missing immutable source')
        if row.get('basis') != 'normative-working-draft' or not row.get('rationale') or not row.get('owner'):
            errors.append(f'{name}: missing authority, rationale or owner')
        if row.get('admission') == 'admitted':
            for field in ('entry_point', 'observer', 'preconditions', 'test_source'):
                if not row.get(field): errors.append(f'{name}: missing {field}')
            for kind in ('positive', 'negative', 'boundary', 'indeterminate', 'false_success'):
                if not row.get('oracles', {}).get(kind): errors.append(f'{name}: missing {kind} oracle')
            target = row.get('entry_point', {})
            if not re.fullmatch(r'[a-f0-9]{40}', target.get('revision', '')):
                errors.append(f'{name}: unpinned executable subject')
        elif row.get('admission') != 'deferred' or not row.get('reopening_condition'):
            errors.append(f'{name}: unowned/non-explicit admission')
    if not seen: errors.append('empty invariant register')
    return errors


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--register', type=Path, default=HERE / 'invariants.json')
    p.add_argument('--source-root', type=Path, help='optional directory containing exact frozen checkouts (vti-spec, cred-spec, task-spec, vti, dtg-credentials)')
    args = p.parse_args()
    doc = json.loads(args.register.read_text())
    errors = validate(doc)
    if args.source_root:
        import hashlib
        aliases = {'trustoverip/dtgwg-vti-spec':'vti-spec', 'trustoverip/dtgwg-cred-spec':'cred-spec', 'trustoverip/dtgwg-trust-tasks-spec':'task-spec', 'OpenVTC/dtg-credentials':'dtg-credentials', 'OpenVTC/verifiable-trust-infrastructure':'vti'}
        for row in doc['invariants']:
            for label in ('source', 'entry_point'):
                ref = row.get(label)
                if not ref: continue
                checkout = args.source_root / aliases[ref['repository']]
                head = subprocess.check_output(['git','-C',str(checkout),'rev-parse','HEAD'],text=True).strip()
                if head != ref['revision']: errors.append(f"{row['id']}: {label} HEAD mismatch")
                text = (checkout / ref['path']).read_text()
                if ref.get('section') and ref['section'].split(';')[0].split(' item')[0] not in text:
                    errors.append(f"{row['id']}: section missing")
                if ref.get('symbol') and ref['symbol'] not in text:
                    errors.append(f"{row['id']}: entry symbol missing")
                for clause in ref.get('clauses', []):
                    match = re.search(r'\*\*'+clause['clause']+r'\*\* — (.*?)(?=\n\n)', text, re.S)
                    if not match or hashlib.sha256(match.group().encode()).hexdigest() != clause['text_sha256']:
                        errors.append(f"{row['id']}: clause missing or changed")
    if errors: raise SystemExit('\n'.join(errors))
    print('PASS invariant register: immutable source, admission, controls and residual ownership; no runtime verdict')

if __name__ == '__main__': main()
