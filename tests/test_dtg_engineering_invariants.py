import copy
import importlib.util
import json
from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('eng_validate', ROOT/'experiments/dtg-engineering-baseline/validate.py')
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)

class InvariantControls(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads((ROOT/'experiments/dtg-engineering-baseline/invariants.json').read_text())
    def test_canonical_register(self):
        self.assertEqual([], MOD.validate(self.doc))
    def test_false_success_controls(self):
        admitted = next(i for i,r in enumerate(self.doc['invariants']) if r['admission']=='admitted')
        for field in ('false_success', 'negative', 'boundary', 'indeterminate'):
            bad = copy.deepcopy(self.doc)
            del bad['invariants'][admitted]['oracles'][field]
            self.assertTrue(MOD.validate(bad))
        bad = copy.deepcopy(self.doc)
        bad['invariants'].append(bad['invariants'][0])
        self.assertTrue(MOD.validate(bad))
        bad = copy.deepcopy(self.doc)
        bad['invariants'][admitted]['entry_point']['revision']='main'
        self.assertTrue(MOD.validate(bad))
        self.assertTrue(MOD.validate({'invariants':[]}))


def verify_native_archive(path):
    import hashlib
    import zipfile
    with zipfile.ZipFile(path) as archive:
        entries = archive.read('SHA256SUMS').decode().splitlines()
        seen = set()
        for line in entries:
            digest, name = line.split('  ', 1)
            if name in seen or hashlib.sha256(archive.read(name)).hexdigest() != digest:
                raise ValueError('duplicate or corrupt observation')
            seen.add(name)
        if seen != set(archive.namelist()) - {'SHA256SUMS'}:
            raise ValueError('unmanifested/missing observation')
        doc = json.loads(archive.read('observations.json'))
        if doc['target']['revision'] != 'cbae70f8b4d3686b982e1358bf5bb389ea08a599':
            raise ValueError('wrong native subject')
        if doc['target']['lock_sha256'] != '005ac82537244c460d47450bacdcdb553c6526d8595f64ff6320cc37daf41572':
            raise ValueError('wrong native lock')
        # These archives record the historical runner, not the working tree.
        if doc['runner_sha256'] != '41e5481e0170062267da4929f85c83c65f0dc0f1494707cfe5bbbcdfeb58ca3a':
            raise ValueError('unexpected historical runner digest')
        if doc['result'] != 'observed' or doc['source_and_lock_integrity'] != 'verified':
            raise ValueError('native baseline not established')
        commands = {r['id']:r for r in doc['commands']}
        for name in ('tests_no_default','tests_all','restored_depth_control'):
            if commands[name]['exit'] != 0 or commands[name]['tests_passed'] <= 0:
                raise ValueError('missing executed positive control')
        if commands['mutation_depth']['exit'] != 101 or not commands['mutation_depth']['expected_failure']:
            raise ValueError('missing killed mutation')
        return doc


class RetainedNativeEvidence(unittest.TestCase):
    def test_local_and_hosted_archives_have_exact_manifested_observations(self):
        import hashlib
        folder = ROOT / 'evidence/dtg-engineering-baseline/credentials-2026-12-07'
        for name in ('native-evidence.zip','hosted-evidence.zip'):
            with self.subTest(archive=name): verify_native_archive(folder/name)
        hosted = json.loads((folder/'hosted-archive.json').read_text())
        self.assertEqual(hosted['digest'], 'sha256:'+hashlib.sha256((folder/'hosted-evidence.zip').read_bytes()).hexdigest())
        digest = (folder/'archive.sha256').read_text().split()[0]
        self.assertEqual(digest, hashlib.sha256((folder/'native-evidence.zip').read_bytes()).hexdigest())

    def test_changed_observation_cannot_reuse_existing_manifest(self):
        import tempfile
        import zipfile
        source = ROOT/'evidence/dtg-engineering-baseline/credentials-2026-12-07/native-evidence.zip'
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp)/'bad.zip'
            with zipfile.ZipFile(source) as original, zipfile.ZipFile(bad,'w') as modified:
                for name in original.namelist():
                    content = original.read(name)
                    if name == 'mutation_depth.stdout': content += b'counterfeit observation'
                    modified.writestr(name,content)
            with self.assertRaisesRegex(ValueError,'corrupt observation'): verify_native_archive(bad)

    def test_coverage_original_bytes_and_scope_are_preserved(self):
        import gzip
        import hashlib
        folder = ROOT/'evidence/dtg-engineering-baseline/credentials-2026-12-07'
        summary = json.loads((folder/'coverage-summary.json').read_text())
        self.assertEqual(summary['raw_sha256'],hashlib.sha256(gzip.decompress((folder/'coverage.json.gz').read_bytes())).hexdigest())
        self.assertEqual({'src/authority.rs','src/delegation.rs'},{r['path'] for r in summary['files']})
        self.assertTrue(all(r['branch_coverage']=='not-instrumented' for r in summary['files']))
