from __future__ import annotations

import csv
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path

import yaml


class ChecklistError(ValueError):
    """Raised when a request or dataset is invalid."""


@dataclass(frozen=True)
class ChecklistRow:
    control_id: str
    domain: str
    control_text: str
    assessment_prompt: str
    status: str
    evidence_reference: str
    owner: str


@dataclass(frozen=True)
class ChecklistDocument:
    organization: str
    system_name: str
    profile: str
    domains: list[str]
    rows: list[ChecklistRow]


def load_request(path: Path) -> dict:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ChecklistError("request file must contain a mapping")
    return raw


def load_controls() -> list[dict]:
    data_path = files("cmmc_checklist_generator").joinpath("data", "controls.yaml")
    raw = yaml.safe_load(data_path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ChecklistError("bundled controls dataset must be a list")
    return raw


def build_checklist(request: dict, controls: list[dict] | None = None) -> ChecklistDocument:
    profile = _required_text(request, "profile")
    organization = _required_text(request, "organization")
    system_name = _required_text(request, "system_name")
    domains = _optional_domains(request.get("domains"))
    default_status = _optional_text(request.get("default_status"), fallback="not-started")
    default_owner = _optional_text(request.get("default_owner"), fallback="")
    owner_by_domain = _optional_owner_map(request.get("owner_by_domain"))
    available_controls = controls if controls is not None else load_controls()

    matching_rows: list[ChecklistRow] = []
    valid_domains = {entry["domain"] for entry in available_controls}

    for domain in domains:
        if domain not in valid_domains:
            raise ChecklistError(f"unknown domain '{domain}'")

    for entry in available_controls:
        _validate_entry(entry)
        profiles = entry["profiles"]
        if profile not in profiles:
            continue
        if domains and entry["domain"] not in domains:
            continue
        matching_rows.append(
            ChecklistRow(
                control_id=entry["control_id"],
                domain=entry["domain"],
                control_text=entry["control_text"],
                assessment_prompt=entry["assessment_prompt"],
                status=default_status,
                evidence_reference="",
                owner=owner_by_domain.get(entry["domain"], default_owner),
            )
        )

    if not matching_rows:
        available_profiles = sorted(
            {profile_name for entry in available_controls for profile_name in entry["profiles"]}
        )
        if profile not in available_profiles:
            raise ChecklistError(
                f"unknown profile '{profile}'. available profiles: {', '.join(available_profiles)}"
            )
        raise ChecklistError("request filters produced zero checklist rows")

    return ChecklistDocument(
        organization=organization,
        system_name=system_name,
        profile=profile,
        domains=domains or sorted({row.domain for row in matching_rows}),
        rows=matching_rows,
    )


def render_markdown(document: ChecklistDocument) -> str:
    lines = [
        f"# CMMC Checklist: {document.system_name}",
        "",
        f"- Organization: {document.organization}",
        f"- Profile: {document.profile}",
        f"- Domains: {', '.join(document.domains)}",
        f"- Control count: {len(document.rows)}",
        "",
        (
            "| Control ID | Domain | Control Text | Assessment Prompt | Status | "
            "Evidence Reference | Owner |"
        ),
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in document.rows:
        lines.append(
            (
                "| {control_id} | {domain} | {control_text} | {assessment_prompt} | "
                "{status} | {evidence_reference} | {owner} |"
            ).format(
                control_id=_escape_pipe(row.control_id),
                domain=_escape_pipe(row.domain),
                control_text=_escape_pipe(row.control_text),
                assessment_prompt=_escape_pipe(row.assessment_prompt),
                status=_escape_pipe(row.status),
                evidence_reference=_escape_pipe(row.evidence_reference),
                owner=_escape_pipe(row.owner),
            )
        )
    return "\n".join(lines) + "\n"


def write_csv(document: ChecklistDocument, path: Path) -> None:
    fieldnames = [
        "control_id",
        "domain",
        "control_text",
        "assessment_prompt",
        "status",
        "evidence_reference",
        "owner",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for row in document.rows:
            writer.writerow(
                {
                    "control_id": row.control_id,
                    "domain": row.domain,
                    "control_text": row.control_text,
                    "assessment_prompt": row.assessment_prompt,
                    "status": row.status,
                    "evidence_reference": row.evidence_reference,
                    "owner": row.owner,
                }
            )


def _required_text(source: dict, key: str) -> str:
    value = source.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ChecklistError(f"'{key}' must be a non-empty string")
    return value.strip()


def _optional_text(value: object, fallback: str) -> str:
    if value is None:
        return fallback
    if not isinstance(value, str):
        raise ChecklistError("optional string fields must be strings")
    return value.strip()


def _optional_domains(value: object) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or not all(
        isinstance(item, str) and item.strip() for item in value
    ):
        raise ChecklistError("'domains' must be a list of non-empty strings")
    return [item.strip().upper() for item in value]


def _optional_owner_map(value: object) -> dict[str, str]:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ChecklistError("'owner_by_domain' must be a mapping")
    normalized: dict[str, str] = {}
    for key, item in value.items():
        if not isinstance(key, str) or not key.strip():
            raise ChecklistError("'owner_by_domain' keys must be non-empty strings")
        if not isinstance(item, str):
            raise ChecklistError("'owner_by_domain' values must be strings")
        normalized[key.strip().upper()] = item.strip()
    return normalized


def _validate_entry(entry: object) -> None:
    if not isinstance(entry, dict):
        raise ChecklistError("each control entry must be a mapping")
    required_keys = {"control_id", "domain", "control_text", "assessment_prompt", "profiles"}
    missing = required_keys - set(entry)
    if missing:
        missing_text = ", ".join(sorted(missing))
        raise ChecklistError(f"control entry missing required keys: {missing_text}")
    if not isinstance(entry["profiles"], list) or not all(
        isinstance(item, str) and item.strip() for item in entry["profiles"]
    ):
        raise ChecklistError("control entry 'profiles' must be a list of profile names")


def _escape_pipe(value: str) -> str:
    return value.replace("|", "\\|")
