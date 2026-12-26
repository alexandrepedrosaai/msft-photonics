from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile
from scripts.inspect_archive import directory_totals


class ArchiveContractTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)/'fixture.zip'

    def test_direct_sizes_do_not_count_descendants(self):
        with ZipFile(self.path,'w') as archive:
            archive.writestr('agent/readme.md','readme')
            archive.writestr('agent/.github/workflows/ci.yml','name: Audit')
        self.assertEqual(directory_totals(self.path),{'agent':6,'agent/.github':0,'agent/.github/workflows':11})

    def test_archive_path_validation(self):
        with ZipFile(self.path,'w') as archive:
            archive.writestr('agent/../injected.txt','bad')
        with self.assertRaises(ValueError):
            directory_totals(self.path)

    def test_empty_subdirectory_is_visible(self):
        with ZipFile(self.path,'w') as archive:
            archive.writestr('agent/readme.md','abc')
            archive.writestr('agent/empty/','')
        self.assertEqual(directory_totals(self.path),{'agent':3,'agent/empty':0})
