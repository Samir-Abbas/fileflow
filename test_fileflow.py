import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from fileflow import categorise, build_plan


class FileFlowTests(unittest.TestCase):
    def test_image(self):
        self.assertEqual(categorise(Path('photo.JPG')), 'Images')

    def test_unknown(self):
        self.assertEqual(categorise(Path('file.xyz')), 'Other')

    def test_no_extension(self):
        self.assertEqual(categorise(Path('LICENSE')), 'Other')

    def test_plan(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'report.pdf'
            source.write_text('sample')
            self.assertEqual(build_plan(root), [(source, root / 'Documents' / source.name)])
            self.assertTrue(source.exists())
            self.assertFalse((root / 'Documents').exists())

    def test_skip_directories_and_dotfiles(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'folder').mkdir()
            (root / '.hidden').touch()
            self.assertEqual(build_plan(root), [])

    def test_missing_directory(self):
        with TemporaryDirectory() as tmp:
            with self.assertRaises(NotADirectoryError):
                build_plan(Path(tmp) / 'missing')


if __name__ == '__main__':
    unittest.main()
