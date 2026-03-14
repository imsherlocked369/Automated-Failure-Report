from ci_reporter.collector import read_log_excerpt
from ci_reporter.llm import build_rule_based_summary
from ci_reporter.models import FailureBundle
from ci_reporter.parser import parse_junit_xml


def test_rule_based_summary_has_expected_keys():
    failures = parse_junit_xml("sample_data/junit.xml")
    log_excerpt = read_log_excerpt("sample_data/test.log")

    bundle = FailureBundle(log_excerpt=log_excerpt, failures=failures)
    summary = build_rule_based_summary(bundle)

    expected_keys = {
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
    }

    assert expected_keys.issubset(summary.keys())
    assert len(summary["failing_tests"]) == 2