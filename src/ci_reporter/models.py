from typing import List, Optional

from pydantic import BaseModel


class FailureCase(BaseModel):
    test_name: str
    error_type: Optional[str] = None
    error_message: Optional[str] = None
    traceback: Optional[str] = None
    file_path: Optional[str] = None


class FailureBundle(BaseModel):
    source: str = "github-actions"
    log_excerpt: str
    failures: List[FailureCase]


class TriageSummary(BaseModel):
    title: str
    severity: str
    suspected_root_cause: str
    failing_tests: List[str]
    error_summary: str
    stack_trace_excerpt: str
    files_involved: List[str]
    reproduction_hint: str
    suggested_next_steps: List[str]
    confidence: float
