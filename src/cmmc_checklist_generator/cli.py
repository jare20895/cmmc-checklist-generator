from __future__ import annotations

from pathlib import Path

import typer

from .core import ChecklistError, build_checklist, load_request, render_markdown, write_csv

app = typer.Typer(help="Generate a compact CMMC self-assessment checklist.")


@app.callback()
def main() -> None:
    """Expose subcommands even when the CLI currently ships one command."""


@app.command("generate")
def generate(
    request_file: Path = typer.Argument(..., exists=True, dir_okay=False, readable=True),
    output_md: Path = typer.Option(..., "--output-md", dir_okay=False),
    output_csv: Path = typer.Option(..., "--output-csv", dir_okay=False),
) -> None:
    """Generate Markdown and CSV checklist outputs from a local request YAML."""

    try:
        request = load_request(request_file)
        document = build_checklist(request)
    except ChecklistError as exc:
        raise typer.BadParameter(str(exc)) from exc

    output_md.parent.mkdir(parents=True, exist_ok=True)
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    output_md.write_text(render_markdown(document), encoding="utf-8")
    write_csv(document, output_csv)
    typer.echo(
        "Generated {count} checklist rows for profile={profile} domains={domains}".format(
            count=len(document.rows),
            profile=document.profile,
            domains=",".join(document.domains),
        )
    )


if __name__ == "__main__":
    app()
