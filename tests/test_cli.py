from __future__ import annotations

import csv
from pathlib import Path

from typer.testing import CliRunner

from cmmc_checklist_generator.cli import app

RUNNER = CliRunner()
FIXTURES = Path(__file__).resolve().parents[1] / "examples"


def test_cli_generates_markdown_and_csv(tmp_path: Path) -> None:
    output_md = tmp_path / "checklist.md"
    output_csv = tmp_path / "checklist.csv"
    result = RUNNER.invoke(
        app,
        [
            "generate",
            str(FIXTURES / "level1-request.yaml"),
            "--output-md",
            str(output_md),
            "--output-csv",
            str(output_csv),
        ],
    )
    assert result.exit_code == 0, result.output
    assert output_md.exists()
    assert output_csv.exists()
    with output_csv.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 7
    assert rows[0]["control_id"] == "AC.L1-3.1.1"
    assert "Generated 7 checklist rows for profile=level-1" in result.output


def test_cli_rejects_invalid_request(tmp_path: Path) -> None:
    invalid_request = tmp_path / "invalid.yaml"
    invalid_request.write_text("profile: level-1\n", encoding="utf-8")
    result = RUNNER.invoke(
        app,
        [
            "generate",
            str(invalid_request),
            "--output-md",
            str(tmp_path / "checklist.md"),
            "--output-csv",
            str(tmp_path / "checklist.csv"),
        ],
    )
    assert result.exit_code == 2
    assert "'organization' must be a non-empty string" in result.output
