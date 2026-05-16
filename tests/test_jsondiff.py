import unittest

from src.jsondiff import diff_values, format_path, render_difference, type_name


class DiffValuesTest(unittest.TestCase):
    def test_identical_documents_have_no_differences(self):
        self.assertEqual(diff_values({'a': 1}, {'a': 1}), [])

    def test_reports_added_removed_and_changed(self):
        left = {'keep': True, 'drop': 1, 'name': 'old'}
        right = {'keep': True, 'name': 'new', 'extra': [1]}
        result = diff_values(left, right)
        self.assertEqual(
            [(item.kind, format_path(item.path)) for item in result],
            [('removed', '$.drop'), ('added', '$.extra'), ('changed', '$.name')],
        )

    def test_ignore_keys_applies_at_every_level(self):
        left = {'ts': 1, 'nested': {'ts': 2, 'value': 3}}
        right = {'ts': 9, 'nested': {'ts': 8, 'value': 4}}
        result = diff_values(left, right, ignore_keys=['ts'])
        self.assertEqual(
            [(item.kind, format_path(item.path)) for item in result],
            [('changed', '$.nested.value')],
        )

    def test_lists_compare_by_index(self):
        result = diff_values([1, 2, 3], [1, 4])
        self.assertEqual(
            [(item.kind, format_path(item.path)) for item in result],
            [('changed', '$[1]'), ('removed', '$[2]')],
        )

    def test_types_are_not_coerced(self):
        result = diff_values({'count': 1}, {'count': True})
        self.assertEqual(result[0].kind, 'type_changed')
        self.assertEqual(render_difference(result[0]), 'type_changed $.count: integer -> boolean')

    def test_null_and_missing_are_different(self):
        result = diff_values({'value': None}, {})
        self.assertEqual(render_difference(result[0]), 'removed $.value: null')

    def test_quoted_paths_for_punctuation(self):
        result = diff_values({'a.b': 1}, {'a.b': 2})
        self.assertEqual(format_path(result[0].path), '$["a.b"]')


class HelpersTest(unittest.TestCase):
    def test_type_names(self):
        self.assertEqual(type_name(None), 'null')
        self.assertEqual(type_name(1), 'integer')
        self.assertEqual(type_name(1.5), 'number')
        self.assertEqual(type_name(True), 'boolean')
        self.assertEqual(type_name([]), 'array')
        self.assertEqual(type_name({}), 'object')


if __name__ == '__main__':
    unittest.main()
