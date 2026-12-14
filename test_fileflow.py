import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from fileflow import categorise, build_plan, move_file, load_rules, open_log, record
import json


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


    def test_move(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'photo.jpg'
            source.write_text('new')
            destination = move_file(*build_plan(root)[0])
            self.assertFalse(source.exists())
            self.assertEqual(destination.read_text(), 'new')

    def test_conflict(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'photo.jpg'
            source.write_text('new')
            folder = root / 'Images'
            folder.mkdir()
            existing = folder / source.name
            existing.write_text('old')
            destination = move_file(*build_plan(root)[0])
            self.assertEqual(destination.name, 'photo_1.jpg')
            self.assertEqual(existing.read_text(), 'old')
            self.assertEqual(destination.read_text(), 'new')

    def test_blocked_destination(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / 'photo.jpg'
            source.write_text('new')
            (root / 'Images').touch()
            with self.assertRaises(OSError):
                move_file(*[(source, root / 'Images' / source.name)][0])
            self.assertEqual(source.read_text(), 'new')


    def test_custom_rules(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'rules.json'
            path.write_text('{"Photos": [".JPG"]}')
            rules = load_rules(path)
            self.assertEqual(categorise(Path('a.jpg'), rules), 'Photos')
            self.assertEqual(categorise(Path('a.pdf'), rules), 'Documents')

    def test_unsafe_rules(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'rules.json'
            path.write_text('{"../escape": [".jpg"]}')
            with self.assertRaises(ValueError):
                load_rules(path)

    def test_log(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            path, log = open_log(root)
            with log:
                record(log, 'moved', root / 'a.jpg', root / 'Images' / 'a.jpg')
            self.assertEqual(json.loads(path.read_text())['event'], 'moved')


if __name__ == '__main__':
    unittest.main()
