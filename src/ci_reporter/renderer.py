import json
from pathlib import Path


def write_outputs(summary: dict, out_dir: str) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    json_path = out / "failure_report.json"
    md_path = out / "failure_report.md"

    json_path.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    failing_tests = "\n".join(f"- {test}" for test in summary["failing_tests"]) or "- (none)"
    files_involved = "\n".join(f"- {path}" for path in summary["files_involved"]) or "- (none)"
    next_steps = "\n".join(f"- {step}" for step in summary["suggested_next_steps"]) or "- (none)"

    md = f"""# CI Failure Report

## Title
{summary["title"]}

## Severity
{summary["severity"]}

## Suspected Root Cause
{summary["suspected_root_cause"]}

## Failing Tests
{failing_tests}

## Error Summary
{summary["error_summary"]}

## Stack Trace Excerpt
```text
{summary["stack_trace_excerpt"]}
```

## Files Involved
{files_involved}

## Reproduction Hint
{summary["reproduction_hint"]}

## Suggested Next Steps
{next_steps}

## Confidence
{summary["confidence"]}
"""

    md_path.write_text(md, encoding="utf-8")
