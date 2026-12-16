import importlib.util
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('advisory_scope', ROOT / 'experiments/dtg-engineering-baseline/advisory_scope.py')
import sys
sys.path.insert(0, str(ROOT / 'experiments/dtg-engineering-baseline'))
scope = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scope)


class AdvisoryScopeControls(unittest.TestCase):
    def test_membership_never_becomes_applicability(self):
        doc = {'vulnerabilities': {'found': True, 'count': 2, 'list': [
            {'package': {'name': 'alpha', 'version': '1.0.0'}, 'advisory': {'id': 'RUSTSEC-2026-0001'}},
            {'package': {'name': 'beta', 'version': '2.0.0'}, 'advisory': {'id': 'RUSTSEC-2026-0002'}}]},
               'warnings': {'yanked': [{'package': {'name': 'gamma', 'version': '3.0.0'}}]}}
        rows = scope.assess(doc, {'rest': {('alpha', '1.0.0')}})
        self.assertEqual(['in-graph', 'outside-graph', 'outside-graph'],
                         [r['selected_graphs']['rest'] for r in rows])
        self.assertEqual({'unresolved'}, {r['applicability'] for r in rows})

    def test_missing_or_malformed_scanner_input_is_not_a_clean_result(self):
        for doc in ({}, {'vulnerabilities': {'found': True, 'count': 1, 'list': [{}]}, 'warnings': {}},
                    {'vulnerabilities': {'found': False, 'count': 0, 'list': []}},
                    {'vulnerabilities': {'found': False, 'count': 0, 'list': []}, 'warnings': {'unsound': {}}},
                    {'vulnerabilities': {'found': True, 'count': 1, 'list': []}, 'warnings': {}}):
            with self.subTest(doc=doc), self.assertRaises(ValueError):
                scope.assess(doc, {'rest': {('alpha', '1.0.0')}})

    def test_graph_rejects_unrecognized_or_empty_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'graph.txt'
            for content in ('', 'cargo tree: error\n'):
                path.write_text(content)
                with self.assertRaises(ValueError): scope.graph(path)
            path.write_text('alpha v1.0.0\nbeta v2.0.0 (/checkout)\n')
            self.assertEqual({('alpha', '1.0.0'), ('beta', '2.0.0')}, scope.graph(path))


ARCHIVES = {
    'credentials': ('c08f049aa56742208a6fc6b20e192ab8dbe1c699df893d69949059920483f46f',
                    'cbae70f8b4d3686b982e1358bf5bb389ea08a599'),
    'vti': ('6ed87d8cc20d1e5b2eda3944d4110f0778ea986cf7ba3b44db2904474f9436a4',
            '2316fbd2f64a5e33f7fff06df7efec2aec4f269c'),
}


def verify_archive(data, target):
    expected_digest, expected_revision = ARCHIVES[target]
    if hashlib.sha256(data).hexdigest() != expected_digest:
        raise ValueError('archive digest mismatch')
    import io
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        entries = archive.read('SHA256SUMS').decode().splitlines()
        names = set()
        for line in entries:
            digest, name = line.split('  ', 1)
            if name in names or hashlib.sha256(archive.read(name)).hexdigest() != digest:
                raise ValueError('corrupt or duplicate observation')
            names.add(name)
        if names != set(archive.namelist()) - {'SHA256SUMS'}:
            raise ValueError('missing or unmanifested observation')
        result = json.loads(archive.read('scope.json'))
        if result['subject']['revision'] != expected_revision or result['subject']['lock_sha256'] != scope.TARGETS[target][1]:
            raise ValueError('wrong target revision or lock')
        if result['database_revision'] != '7720381ba9643c278c87f0a39c94c5e129d1522d':
            raise ValueError('wrong database revision')
        if result['audit_sha256'] != hashlib.sha256(archive.read('audit.json')).hexdigest():
            raise ValueError('raw scan mismatch')
        graphs = {}
        for name, descriptor in result['graphs'].items():
            data = archive.read(name + '.txt')
            if hashlib.sha256(data).hexdigest() != descriptor['sha256']:
                raise ValueError('graph digest mismatch')
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / 'graph.txt'
                path.write_bytes(data)
                graphs[name] = scope.graph(path)
            if len(graphs[name]) != descriptor['package_count']:
                raise ValueError('graph package count mismatch')
        if result['signals'] != scope.assess(json.loads(archive.read('audit.json')), graphs):
            raise ValueError('derived signal rows mismatch')
        if any(row['applicability'] != 'unresolved' for row in result['signals']):
            raise ValueError('unsupported applicability verdict')
        return result


class RetainedAdvisoryEvidence(unittest.TestCase):
    def test_archive_subject_integrity_and_unresolved_verdicts(self):
        folder = ROOT / 'evidence/dtg-engineering-baseline/advisory-2026-12-16'
        for target in ARCHIVES:
            with self.subTest(target=target):
                result = verify_archive((folder / (target + '.zip')).read_bytes(), target)
                self.assertEqual(1 if target == 'credentials' else 19,
                                 sum(row['category'] == 'vulnerability' for row in result['signals']))

    def test_changed_archive_cannot_reuse_evidence_digest(self):
        data = bytearray((ROOT / 'evidence/dtg-engineering-baseline/advisory-2026-12-16/vti.zip').read_bytes())
        data[10] ^= 1
        with self.assertRaisesRegex(ValueError, 'archive digest mismatch'):
            verify_archive(bytes(data), 'vti')


if __name__ == '__main__': unittest.main()
