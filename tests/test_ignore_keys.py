import unittest

from src.jsondiff import collect_ignore_keys, diff_values, format_path


class IgnoreKeysTest(unittest.TestCase):
    def test_collects_repeated_and_comma_values(self):
        self.assertEqual(collect_ignore_keys(['ts, id', 'meta']), {'ts', 'id', 'meta'})

    def test_ignores_keys_inside_arrays(self):
        left = [{'ts': 1, 'value': 'a'}]
        right = [{'ts': 2, 'value': 'b'}]
        result = diff_values(left, right, ignore_keys=['ts'])
        self.assertEqual([format_path(item.path) for item in result], ['$[0].value'])

    def test_ignored_key_does_not_hide_sibling_changes(self):
        result = diff_values({'ts': 1, 'count': 1}, {'ts': 2, 'count': 2}, ignore_keys={'ts'})
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].kind, 'changed')


if __name__ == '__main__':
    unittest.main()
