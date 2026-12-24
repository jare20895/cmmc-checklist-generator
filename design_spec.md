# Design Spec: cmmc-checklist-generator

## Product Intent
Generate a compact CMMC or NIST-style self-assessment checklist from a selected control set and maturity scope.

## Target User
- GovCon startup preparing for CMMC readiness work
- Compliance lead creating a lightweight internal checklist

## V1 Outcome
Select a baseline profile and output a Markdown or CSV checklist with implementation prompts and evidence placeholders.

## Inputs
- Selected framework profile
- Optional subset of domains
- Optional organization name or system scope

## Outputs
- Markdown checklist
- CSV export for spreadsheet tracking

## Checklist Fields
- `control_id`
- `control_text`
- `assessment_prompt`
- `status`
- `evidence_reference`
- `owner`

## Core Workflow
1. Load a curated baseline control dataset.
2. Filter to selected profile or domains.
3. Expand each control into checklist rows with prompts.
4. Render Markdown and CSV outputs.

## Non-Goals
- Official assessment scoring
- Framework licensing redistribution beyond curated metadata
- Workflow collaboration

## Acceptance Criteria
- Produces a useful self-assessment checklist quickly
- Keeps the dataset small and understandable
- Supports one documented baseline cleanly
