from ci_reporter.parser import parse_junit_xml


def test_parse_junit_xml_reads_failures():
    failures = parse_junit_xml("sample_data/junit.xml")
    assert len(failures) == 2

    first = failures[0]
    assert first.test_name == "tests.test_auth::test_user_login"
    assert first.error_type == "AssertionError"
    assert "Expected token to be present" in (first.error_message or "")