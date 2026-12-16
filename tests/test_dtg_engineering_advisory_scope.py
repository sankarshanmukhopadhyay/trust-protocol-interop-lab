import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('advisory_scope', ROOT / 'experiments/dtg-engineering-baseline/advisory_scope.py')
import sys
sys.path.insert(0, str(ROOT / 'experiments/dtg-engineering-baseline'))
scope = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scope)


class AdvisoryScopeControls(unittest.TestCase):
    def test_membership_never_becomes_applicability(self):
        doc = {'vulnerabilities': {'list': [
            {'package': {'name': 'alpha', 'version': '1.0.0'}, 'advisory': {'id': 'RUSTSEC-2026-0001'}},
            {'package': {'name': 'beta', 'version': '2.0.0'}, 'advisory': {'id': 'RUSTSEC-2026-0002'}}]},
               'warnings': {'yanked': [{'package': {'name': 'gamma', 'version': '3.0.0'}}]}}
        rows = scope.assess(doc, {'rest': {('alpha', '1.0.0')}})
        self.assertEqual(['in-graph', 'outside-graph', 'outside-graph'],
                         [r['selected_graphs']['rest'] for r in rows])
        self.assertEqual({'unresolved'}, {r['applicability'] for r in rows})

    def test_missing_or_malformed_scanner_input_is_not_a_clean_result(self):
        for doc in ({}, {'vulnerabilities': {'list': [{}]}},
                    {'vulnerabilities': {'list': []}, 'warnings': {'unsound': {}}}):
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


if __name__ == '__main__': unittest.main()
