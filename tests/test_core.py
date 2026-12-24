from __future__ import annotations

from pathlib import Path

import pytest

from cmmc_checklist_generator.core import (
    ChecklistError,
    build_checklist,
    load_request,
    render_markdown,
)

FIXTURES = Path(__file__).resolve().parents[1] / "examples"


def test_build_level1_full_profile_has_expected_row_count() -> None:
    request = load_request(FIXTURES / "level1-request.yaml")
    document = build_checklist(request)
    assert document.profile == "level-1"
    assert len(document.rows) == 7
    assert document.domains == ["AC", "IA", "MP", "PE", "SC", "SI"]


def test_build_level1_domain_filter_scopes_rows() -> None:
    request = load_request(FIXTURES / "level1-ac-ia-request.yaml")
    document = build_checklist(request)
    assert [row.control_id for row in document.rows] == [
        "AC.L1-3.1.1",
        "AC.L1-3.1.2",
        "IA.L1-3.5.1",
    ]
    assert [row.owner for row in document.rows] == [
        "IT Manager",
        "IT Manager",
        "IAM Administrator",
    ]


def test_invalid_domain_raises_useful_error() -> None:
    request = load_request(FIXTURES / "level1-request.yaml")
    request["domains"] = ["ZZ"]
    with pytest.raises(ChecklistError, match="unknown domain 'ZZ'"):
        build_checklist(request)


def test_unknown_profile_raises_useful_error() -> None:
    request = load_request(FIXTURES / "level1-request.yaml")
    request["profile"] = "level-9"
    with pytest.raises(ChecklistError, match="unknown profile 'level-9'"):
        build_checklist(request)


def test_markdown_contains_metadata_and_owner_defaults() -> None:
    request = load_request(FIXTURES / "level1-request.yaml")
    output = render_markdown(build_checklist(request))
    assert "- Profile: level-1" in output
    assert "| MP.L1-3.8.3 | MP |" in output
    assert "| not-started |  | Compliance Lead |" in output
