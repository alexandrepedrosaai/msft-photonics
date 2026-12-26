import json
from pathlib import Path
import tempfile
import unittest
from scripts.compare_reports import METRICS, compare, read_report


class ReportComparisonTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)/'test.json'
        self.row = dict(zip(METRICS, (0.1,0.09,0.11,3,0.5)))

    def load(self, mapping):
        self.path.write_text(json.dumps(mapping), encoding='utf8')
        return read_report(self.path)

    def test_load_and_match(self):
        value = self.load({'transport':{'test':self.row},'unrelated':{'anything':True}})
        self.assertEqual(compare(value,value,0,0),[])

    def test_records_metric_and_delta(self):
        baseline = self.load({'transport':{'test':self.row}})
        candidate = self.load({'transport':{'test':dict(self.row,link_completion_s=0.13)}})
        change, = compare(baseline,candidate,1e-9,1e-15)
        self.assertEqual(change['case'],'test')
        self.assertEqual(change['metric'],'link_completion_s')
        self.assertAlmostEqual(change['delta'],0.02)

    def test_rejects_different_case_names(self):
        with self.assertRaises(ValueError):
            compare({'first':self.row},{'second':self.row},1e-9,1e-15)

    def test_rejects_non_scalar_field(self):
        for invalid in (True, '0.1', None, -1, float('nan')):
            with self.subTest(value=invalid), self.assertRaises(ValueError):
                self.load({'transport':{'test':dict(self.row,propagation_s=invalid)}})
