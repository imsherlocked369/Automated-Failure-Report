import json
import os
from typing import Any

from .models import FailureBundle


TRIAGE_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "severity": {"type": "string"},
        "suspected_root_cause": {"type": "string"},
        "failing_tests": {"type": "array", "items": {"type": "string"}},
        "error_summary": {"type": "string"},
        "stack_trace_excerpt": {"type": "string"},
        "files_involved": {"type": "array", "items": {"type": "string"}},
        "reproduction_hint": {"type": "string"},
        "suggested_next_steps": {"type": "array", "items": {"type": "string"}},
        "confidence": {"type": "number"},
    },
    "required": [
        "title",
        "severity",
        "suspected_root_cause",
        "failing_tests",
        "error_summary",
        "stack_trace_excerpt",
        "files_involved",
        "reproduction_hint",
        "suggested_next_steps",
        "confidence",
    ],
    "additionalProperties": False,
}


def _unique_non_empty(values: list[str | None]) -> list[str]:
    seen: list[str] = []
    for value in values:
        if not value:
            continue
        if value not in seen:
            seen.append(value)
    return seen


def build_rule_based_summary(bundle: FailureBundle) -> dict:
    failures = bundle.failures
    failure_count = len(failures)

    failing_tests = _unique_non_empty([case.test_name for case in failures])
    files_involved = _unique_non_empty([case.file_path for case in failures])
    error_messages = _unique_non_empty([case.error_message for case in failures])
    error_types = _unique_non_empty([case.error_type for case in failures])

    if failure_count >= 4:
        severity = "critical"
    elif failure_count >= 2:
        severity = "high"
    elif failure_count == 1:
        severity = "medium"
    else:
        severity = "low"

    suspected_root_cause = (
        error_messages[0]
        if error_messages
        else (error_types[0] if error_types else "Failure details were not explicit in artifacts.")
    )

    summary_parts: list[str] = []
    if error_types:
        summary_parts.append(f"Error types: {', '.join(error_types)}.")
    if error_messages:
        summary_parts.append(f"Top messages: {' | '.join(error_messages[:3])}.")
    if not summary_parts:
        summary_parts.append("Failures were detected in CI logs and JUnit output.")
    error_summary = " ".join(summary_parts)

    stack_trace_excerpt = next((case.traceback for case in failures if case.traceback), None)
    if not stack_trace_excerpt:
        stack_trace_excerpt = bundle.log_excerpt[-1200:] if bundle.log_excerpt else "No traceback available."

    suggested_next_steps = [
        "Re-run the failing tests locally with verbose output to confirm reproducibility.",
        "Inspect the first failing test and recent related code changes.",
        "Check dependency/service health for upstream runtime failures.",
    ]

    return {
        "title": f"{failure_count} failing test(s) detected in CI run",
        "severity": severity,
        "suspected_root_cause": suspected_root_cause,
        "failing_tests": failing_tests,
        "error_summary": error_summary,
        "stack_trace_excerpt": stack_trace_excerpt[:2000],
        "files_involved": files_involved,
        "reproduction_hint": "Run the failing tests locally with `pytest -k '<test_name>' -vv`.",
        "suggested_next_steps": suggested_next_steps,
        "confidence": 0.65 if failure_count > 0 else 0.3,
    }


def get_client_and_model() -> tuple[Any, str]:
    provider = os.getenv("LLM_PROVIDER", "groq").lower()
    model = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")

    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError(
            "The `openai` package is required for LLM mode. Install with `pip install .[llm]`."
        ) from exc

    if provider == "groq":
        client = OpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=os.environ["GROQ_API_KEY"],
        )
        return client, model

    if provider == "together":
        client = OpenAI(
            base_url="https://api.together.xyz/v1",
            api_key=os.environ["TOGETHER_API_KEY"],
        )
        return client, model

    if provider == "hf":
        client = OpenAI(
            base_url="https://router.huggingface.co/v1",
            api_key=os.environ["HF_TOKEN"],
        )
        return client, model

    raise ValueError(f"Unsupported LLM_PROVIDER: {provider}")


def summarize_failure(bundle: FailureBundle, skip_llm: bool = False) -> dict:
    if skip_llm:
        return build_rule_based_summary(bundle)

    client, model = get_client_and_model()

    system_prompt = (
        "You are a CI failure triage assistant. "
        "Analyze the failure bundle and return a concise engineering triage summary. "
        "Do not invent missing facts. Prefer concrete root-cause hypotheses over generic advice."
    )

    user_prompt = f"""
Failure bundle:
{bundle.model_dump_json(indent=2)}
"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "triage_summary",
                "strict": True,
                "schema": TRIAGE_SCHEMA,
            },
        },
    )

    content = response.choices[0].message.content
    if not content:
        raise ValueError("LLM returned empty summary content.")
    return json.loads(content)
