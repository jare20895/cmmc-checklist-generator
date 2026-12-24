# Validation

## Command

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
python -m ruff check .
cmmc-checklist generate \
  ./examples/level1-request.yaml \
  --output-md ./examples/generated-level1.md \
  --output-csv ./examples/generated-level1.csv
diff -u ./examples/expected-level1.md ./examples/generated-level1.md
diff -u ./examples/expected-level1.csv ./examples/generated-level1.csv
```

## Input used

- Request file: `examples/level1-request.yaml`
- Bundled control dataset: `src/cmmc_checklist_generator/data/controls.yaml`

## Observed output

- `pytest`: all tests passed
- `ruff check`: passed with no findings
- CLI summary: `Generated 7 checklist rows for profile=level-1 domains=AC,IA,MP,PE,SC,SI`
- Both `diff` commands produced no output

## Why this demonstrates correct behavior

- The generated Markdown matches the checked-in expected checklist exactly.
- The generated CSV matches the checked-in expected spreadsheet export exactly.
- Tests cover full-profile generation, domain filtering, invalid domain handling, invalid profile handling, and CLI file generation.
