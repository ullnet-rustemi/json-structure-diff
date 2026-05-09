'''Structural diff for JSON documents.'''
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

MISSING = object()


@dataclass(frozen=True)
class Difference:
    kind: str
    path: tuple[Any, ...]
    old: Any
    new: Any


def load_document(path: str) -> Any:
    with Path(path).open('r', encoding='utf-8') as handle:
        return json.load(handle)


def type_name(value: Any) -> str:
    if value is MISSING:
        return 'missing'
    if value is None:
        return 'null'
    if isinstance(value, bool):
        return 'boolean'
    if isinstance(value, int):
        return 'integer'
    if isinstance(value, float):
        return 'number'
    if isinstance(value, str):
        return 'string'
    if isinstance(value, list):
        return 'array'
    if isinstance(value, dict):
        return 'object'
    return type(value).__name__


def format_path(parts: tuple[Any, ...]) -> str:
    path = '$'
    for part in parts:
        if isinstance(part, int):
            path += f'[{part}]'
        elif part.isidentifier():
            path += f'.{part}'
        else:
            path += f'[{json.dumps(part, ensure_ascii=False)}]'
    return path


def _compare(left: Any, right: Any, path: tuple[Any, ...], ignore_keys: frozenset[str]) -> list[Difference]:
    if left is MISSING:
        return [Difference('added', path, MISSING, right)]
    if right is MISSING:
        return [Difference('removed', path, left, MISSING)]
    if type(left) is not type(right):
        return [Difference('type_changed', path, left, right)]
    if isinstance(left, dict):
        differences: list[Difference] = []
        keys = sorted(set(left) | set(right))
        for key in keys:
            if key in ignore_keys:
                continue
            differences.extend(
                _compare(left.get(key, MISSING), right.get(key, MISSING), path + (key,), ignore_keys)
            )
        return differences
    if isinstance(left, list):
        differences = []
        length = max(len(left), len(right))
        for index in range(length):
            left_item = left[index] if index < len(left) else MISSING
            right_item = right[index] if index < len(right) else MISSING
            differences.extend(_compare(left_item, right_item, path + (index,), ignore_keys))
        return differences
    if left != right:
        return [Difference('changed', path, left, right)]
    return []


def diff_values(left: Any, right: Any, ignore_keys: Iterable[str] = ()) -> list[Difference]:
    return _compare(left, right, (), frozenset(ignore_keys))


def render_value(value: Any) -> str:
    if value is MISSING:
        return '<missing>'
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def render_difference(difference: Difference) -> str:
    location = format_path(difference.path)
    if difference.kind == 'added':
        return f'added {location}: {render_value(difference.new)}'
    if difference.kind == 'removed':
        return f'removed {location}: {render_value(difference.old)}'
    if difference.kind == 'type_changed':
        return f'type_changed {location}: {type_name(difference.old)} -> {type_name(difference.new)}'
    return f'changed {location}: {render_value(difference.old)} -> {render_value(difference.new)}'


def collect_ignore_keys(values: Iterable[str]) -> set[str]:
    keys: set[str] = set()
    for value in values:
        for item in value.split(','):
            key = item.strip()
            if key:
                keys.add(key)
    return keys


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog='jsondiff', description='Compare two JSON documents by structure.')
    parser.add_argument('left', help='path to the original JSON file')
    parser.add_argument('right', help='path to the updated JSON file')
    parser.add_argument(
        '--ignore-keys',
        action='append',
        default=[],
        metavar='KEY',
        help='object key to skip; repeat the flag or use commas',
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        left = load_document(args.left)
        right = load_document(args.right)
    except (OSError, json.JSONDecodeError) as exc:
        print(f'jsondiff: {exc}', file=sys.stderr)
        return 2
    ignore_keys = collect_ignore_keys(args.ignore_keys)
    differences = diff_values(left, right, ignore_keys=ignore_keys)
    for difference in differences:
        print(render_difference(difference))
    return 0 if not differences else 1


if __name__ == '__main__':
    raise SystemExit(main())
