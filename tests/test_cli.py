import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from src.jsondiff import main


class CliTest(unittest.TestCase):
    def _write(self, directory: Path, name: str, payload: object) -> Path:
        path = directory / name
        path.write_text(json.dumps(payload), encoding='utf-8')
        return path

    def test_equal_files_exit_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            left = self._write(root, 'left.json', {'a': 1})
            right = self._write(root, 'right.json', {'a': 1})
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main([str(left), str(right)])
            self.assertEqual(code, 0)
            self.assertEqual(output.getvalue(), '')

    def test_changed_files_exit_one_and_print_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            left = self._write(root, 'left.json', {'service': {'replicas': 2}})
            right = self._write(root, 'right.json', {'service': {'replicas': 3}})
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main([str(left), str(right)])
            self.assertEqual(code, 1)
            self.assertIn('changed $.service.replicas: 2 -> 3', output.getvalue())

    def test_ignore_keys_flag_accepts_commas(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            left = self._write(root, 'left.json', {'ts': 1, 'id': 2, 'value': 3})
            right = self._write(root, 'right.json', {'ts': 9, 'id': 8, 'value': 4})
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main([str(left), str(right), '--ignore-keys', 'ts,id'])
            self.assertEqual(code, 1)
            self.assertEqual(output.getvalue().strip(), 'changed $.value: 3 -> 4')

    def test_invalid_json_exits_two(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            left = root / 'left.json'
            left.write_text('{', encoding='utf-8')
            right = self._write(root, 'right.json', {'a': 1})
            error = io.StringIO()
            with contextlib.redirect_stderr(error):
                code = main([str(left), str(right)])
            self.assertEqual(code, 2)
            self.assertIn('jsondiff:', error.getvalue())


if __name__ == '__main__':
    unittest.main()
