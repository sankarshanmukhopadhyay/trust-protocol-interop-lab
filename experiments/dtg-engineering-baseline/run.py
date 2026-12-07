#!/usr/bin/env python3
"""Run a bounded locked native baseline. Nonzero/blocked is never target PASS."""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SPEC = importlib.util.spec_from_file_location('inventory', ROOT / 'experiments/dtg-engineering-inventory/collect.py')
INV = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(INV)
TARGETS = {
    'credentials': ('OpenVTC/dtg-credentials', '005ac82537244c460d47450bacdcdb553c6526d8595f64ff6320cc37daf41572'),
    'vti': ('OpenVTC/verifiable-trust-infrastructure', '29790be4507f147f9c0cf39d96d767a7b527421978b3a2ebb3a2cbf5f3f463fb'),
}


def identity(checkout, repository, pin, lock_hash):
    def git(*args):
        return subprocess.check_output(['git', '-C', str(checkout), *args], text=True).strip()
    if git('rev-parse', 'HEAD') != pin: raise ValueError('target HEAD mismatch')
    if git('remote', 'get-url', 'origin').removesuffix('.git') != 'https://github.com/' + repository:
        raise ValueError('target origin mismatch')
    status = git('status', '--porcelain', '--untracked-files=all')
    if status not in ('', '?? Cargo.lock') or git('diff', 'HEAD', '--'):
        raise ValueError('target source is not clean')
    if INV.digest(checkout / 'Cargo.lock') != lock_hash: raise ValueError('target lock mismatch')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--target', choices=TARGETS, required=True)
    p.add_argument('--checkout', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--build-jobs', type=int, choices=(1, 2), default=2)
    p.add_argument('--command-timeout', type=int, default=2400)
    args = p.parse_args()
    if not 1 <= args.command_timeout <= 3600: p.error('command timeout must be 1..3600 seconds')
    checkout, out = args.checkout.resolve(), args.output.resolve()
    repository, lock_hash = TARGETS[args.target]
    pin = INV.PINS[repository]
    identity(checkout, repository, pin, lock_hash)
    out.mkdir(parents=True, exist_ok=False)
    records = []
    os.environ.update(CARGO_BUILD_JOBS=str(args.build_jobs), CARGO_INCREMENTAL='0', CARGO_PROFILE_DEV_DEBUG='line-tables-only', CARGO_PROFILE_TEST_DEBUG='line-tables-only', GIT_TERMINAL_PROMPT='0')
    def run(name, argv, *, test=False, expected_failure=False):
        # GNU timeout bounds the process group, including compiler children.
        ok = INV.command(checkout, out, name, ['timeout', '--kill-after=10s', str(args.command_timeout) + 's', *argv], records, timeout=args.command_timeout + 15)
        record = records[-1]
        text = (out / (name + '.stdout')).read_text(errors='replace')
        if expected_failure:
            # A missing compiler, timeout or build failure cannot kill this mutation.
            ok = record['exit'] == 101 and 'test result: FAILED. 0 passed; 1 failed;' in text
        elif test:
            counts = re.findall(r'test result: ok\. (\d+) passed;', text)
            record['tests_passed'] = sum(map(int, counts))
            ok = ok and record['tests_passed'] > 0
        record['expected_failure'] = expected_failure
        record['assessment'] = 'observed' if ok else 'blocked-or-failed'
        record['evidence_class'] = 'target-native-mutation' if expected_failure else ('target-native' if test else 'tool-or-build-observation')
        return ok
    runner_digest = INV.digest(Path(__file__))
    started = datetime.now(timezone.utc).isoformat()
    all_ok = True
    try:
        for name, argv in [('rustc',['rustc','+1.95.0','--version','--verbose']), ('cargo',['cargo','+1.95.0','--version']), ('runner',['git','-C',str(ROOT),'rev-parse','HEAD'])]:
            all_ok = run(name, argv) and all_ok
        all_ok = run('metadata', ['cargo','+1.95.0','metadata','--locked','--format-version','1']) and all_ok
        if args.target == 'credentials':
            for profile, flags in [('no_default',['--no-default-features']), ('all',['--all-features'])]:
                all_ok = run('tests_'+profile, ['cargo','+1.95.0','test','--locked',*flags], test=True) and all_ok
            all_ok = run('clippy',['cargo','+1.95.0','clippy','--locked','--all-targets','--all-features','--','-D','warnings']) and all_ok
            # Target mutation: challenge a real authority verifier test through cargo.
            # Exact original bytes restored even after timeout or exceptions.
            path = checkout / 'src/authority.rs'
            original = path.read_bytes()
            needle = b'if chain.len() > MAX_CHAIN_DEPTH {'
            if original.count(needle) != 1: raise ValueError('mutation anchor is ambiguous')
            try:
                path.write_bytes(original.replace(needle, b'if false {', 1))
                all_ok = run('mutation_depth', ['cargo','+1.95.0','test','--locked','--test','authority_chain','a_chain_deeper_than_the_ceiling_is_refused','--','--exact'], expected_failure=True) and all_ok
            finally:
                path.write_bytes(original)
            all_ok = run('restored_depth_control', ['cargo','+1.95.0','test','--locked','--test','authority_chain','a_chain_deeper_than_the_ceiling_is_refused','--','--exact'], test=True) and all_ok
        else:
            prefix = ['cargo','+1.95.0','test','--locked','-p','vta-service','--no-default-features','--features','rest']
            built = run('vta_library_build', [*prefix, '--lib', '--no-run'])
            all_ok = built and run('vta_library', [*prefix, '--lib'], test=True) and all_ok
            all_ok = run('vta_idempotency', [*prefix,'--test','it','idempotency_trust_task::'], test=True) and all_ok
            all_ok = run('vta_accepted_ids', [*prefix,'--test','it','accepted_ids_record::'], test=True) and all_ok
            all_ok = run('vta_clippy',['cargo','+1.95.0','clippy','--locked','-p','vta-service','--all-targets','--no-default-features','--features','rest','--','-D','warnings']) and all_ok
        # Static unsafe census is inventory, not a vulnerability finding.
        sources = sorted(checkout.rglob('*.rs'))
        unsafe = []
        for path in sources:
            if 'target' in path.relative_to(checkout).parts: continue
            for number, line in enumerate(path.read_text(errors='replace').splitlines(), 1):
                if re.search(r'\bunsafe\b', line): unsafe.append({'path':str(path.relative_to(checkout)), 'line':number})
        (out / 'unsafe-inventory.json').write_text(json.dumps(unsafe, indent=2)+'\n')
    except BaseException:
        all_ok = False
        raise
    finally:
        try:
            identity(checkout, repository, pin, lock_hash)
            if INV.digest(Path(__file__)) != runner_digest: raise ValueError('runner changed during execution')
            integrity = 'verified'
        except (ValueError, OSError, subprocess.SubprocessError) as exc:
            integrity = str(exc)
            all_ok = False
        report = {'scope':'bounded native baseline, no conformance/deployment or independent assurance', 'target':{'repository':repository,'revision':pin,'lock_sha256':lock_hash}, 'runner_sha256':runner_digest, 'runner_revision':subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip(), 'started_at':started,'completed_at':datetime.now(timezone.utc).isoformat(),'platform':platform.platform(),'resource_budget':{'build_jobs':args.build_jobs,'command_timeout_seconds':args.command_timeout},'commands':records,'source_and_lock_integrity':integrity,'result':'observed' if all_ok else 'blocked-or-failed','not_executed':['whole-workspace/platform matrix','dependency advisory/license checks (separate tool admission required)','coverage percentage','deployment secret scan','independent reproduction'], 'interpretation':'Successful command is not a passing invariant; map native assertions and limitations to invariants.json.'}
        (out / 'observations.json').write_text(json.dumps(report, indent=2)+'\n')
        files = sorted(p for p in out.rglob('*') if p.is_file())
        (out / 'SHA256SUMS').write_text(''.join(f'{INV.digest(p)}  {p.relative_to(out)}\n' for p in files))
    return 0 if all_ok else 1

if __name__ == '__main__':
    try: raise SystemExit(main())
    except (ValueError, OSError, subprocess.SubprocessError) as exc: raise SystemExit(str(exc))
