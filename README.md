# json-structure-diff

Small structural diff tool for JSON files. It walks both documents and reports added, removed, changed, and type-changed values using JSONPath-like locations. Built as a learning project around recursion, path formatting, and the standard library.

## Why this exists
- Need to compare config snapshots without a full JSON Schema toolchain.
- Want stable paths that can be pasted into a review comment.
- Prefer a single file script over a service or dependency.

## What it does
- Loads two UTF-8 JSON files with `json.load`.
- Compares objects, arrays, and scalar values recursively.
- Prints one line per difference and exits 1 when changes exist.
- Exits 0 for equal documents, 2 for unreadable files or invalid JSON.
- Skips keys named with `--ignore-keys` at every object level.

## Edge cases
- Array order matters; shifted items show up as changed paths.
- Extra array items are reported as added or removed by index.
- `true` and `1` are different types, not equal values.
- Missing keys are tracked separately from keys set to `null`.
- Only keys are ignored, not values or whole nested branches.

## Usage
```sh
python -m src.jsondiff before.json after.json --ignore-keys ts
```
Sample output:
```text
changed $.service.replicas: 2 -> 3
added $.service.labels.tier: "api"
removed $.service.legacy
```
Keys with dots or brackets are quoted in paths.

## Tests
```sh
python -m unittest discover -s tests -v
```
Caveats: no JSON Schema validation, no patch output, and no YAML support.
