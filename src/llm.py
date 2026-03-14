import json
import os
from openai import OpenAI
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
        "confidence": {"type": "number"}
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
        "confidence"
    ],
    "additionalProperties": False
}


def get_client_and_model():
    provider = os.getenv("LLM_PROVIDER", "groq").lower()
    model = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")

    if provider == "groq":
        client = OpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=os.environ["GROQ_API_KEY"]
        )
        return client, model

    if provider == "together":
        client = OpenAI(
            base_url="https://api.together.xyz/v1",
            api_key=os.environ["TOGETHER_API_KEY"]
        )
        return client, model

    if provider == "hf":
        client = OpenAI(
            base_url="https://router.huggingface.co/v1",
            api_key=os.environ["HF_TOKEN"]
        )
        return client, model

    raise ValueError(f"Unsupported LLM_PROVIDER: {provider}")


def summarize_failure_ollama(bundle: FailureBundle) -> dict:
    model = os.getenv("LLM_MODEL", "qwen2.5:7b-instruct")

    prompt = f"""
You are a CI failure triage assistant.
Return only JSON matching the schema.

Failure bundle:
{bundle.model_dump_json(indent=2)}
"""

    response = ollama.chat(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        format=TRIAGE_SCHEMA,
        options={"temperature": 0.2}
    )

    return json.loads(response["message"]["content"])


def summarize_failure(bundle: FailureBundle) -> dict:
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
                "schema": TRIAGE_SCHEMA
            }
        }
    )

    return json.loads(response.choices[0].message.content)