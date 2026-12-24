# cmmc-checklist-generator

`cmmc-checklist-generator` is a local Python CLI that turns a small YAML request into a deterministic CMMC self-assessment checklist in Markdown and CSV.

## Scope

This v1 ships a bundled curated control dataset for:

- `level-1`
- `level-2-core`

It supports optional domain filtering and owner defaults. It does not score compliance or replace a formal assessment.

## Request file

The request YAML supports:

- `organization`
- `system_name`
- `profile`
- `domains` (optional list like `["AC", "IA"]`)
- `default_status` (optional, defaults to `not-started`)
- `default_owner` (optional)
- `owner_by_domain` (optional mapping)

## Install

```bash
python -m pip install -e ".[dev]"
```

## Usage

```bash
cmmc-checklist generate \
  ./examples/level1-request.yaml \
  --output-md ./examples/generated-level1.md \
  --output-csv ./examples/generated-level1.csv
```

Generate a scoped subset:

```bash
cmmc-checklist generate \
  ./examples/level1-ac-ia-request.yaml \
  --output-md ./examples/generated-ac-ia.md \
  --output-csv ./examples/generated-ac-ia.csv
```

## Output fields

Each checklist row contains:

- `control_id`
- `domain`
- `control_text`
- `assessment_prompt`
- `status`
- `evidence_reference`
- `owner`

## Dataset assumptions

- The bundled dataset is a small curated starter set for internal readiness work.
- It is intentionally compact and not a licensed redistribution of a full framework catalog.
- Profile names are repo-local shorthand chosen for this tool.

## Development

```bash
python -m pytest -q
python -m ruff check .
```

## Non-goals

- official scoring
- workflow collaboration
- remote APIs or hosted services
