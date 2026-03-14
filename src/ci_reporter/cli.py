import typer
from rich.console import Console

from .collector import read_log_excerpt
from .llm import summarize_failure
from .models import FailureBundle
from .parser import parse_junit_xml
from .renderer import write_outputs

app = typer.Typer(no_args_is_help=True)
console = Console()


@app.callback()
def main() -> None:
    """CLI entrypoint for CI triage operations."""


@app.command()
def triage(
    logs: str = typer.Option(..., "--logs", help="Path to CI/test log file"),
    junit: str = typer.Option(..., "--junit", help="Path to JUnit XML file"),
    out: str = typer.Option("outputs", "--out", help="Output directory"),
    skip_llm: bool = typer.Option(
        False,
        "--skip-llm",
        help="Use deterministic rule-based summary instead of an LLM",
    ),
) -> None:
    """Parse logs and JUnit reports, then generate a triage report."""
    console.print("[bold cyan]Reading CI artifacts...[/bold cyan]")
    failures = parse_junit_xml(junit)
    excerpt = read_log_excerpt(logs)

    bundle = FailureBundle(
        log_excerpt=excerpt,
        failures=failures,
    )

    console.print(f"[green]Detected {len(failures)} failing test(s).[/green]")
    console.print("[bold cyan]Generating triage summary...[/bold cyan]")

    summary = summarize_failure(bundle, skip_llm=skip_llm)
    write_outputs(summary, out)

    console.print(f"[bold green]Report written to:[/bold green] {out}")


if __name__ == "__main__":
    app()
