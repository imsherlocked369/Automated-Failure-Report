from xml.etree import ElementTree as ET

from .models import FailureCase


def parse_junit_xml(path: str) -> list[FailureCase]:
    tree = ET.parse(path)
    root = tree.getroot()

    failures: list[FailureCase] = []

    for testcase in root.iter("testcase"):
        node = testcase.find("failure")
        if node is None:
            node = testcase.find("error")

        if node is None:
            continue

        classname = testcase.attrib.get("classname", "").strip()
        name = testcase.attrib.get("name", "").strip()
        test_name = f"{classname}::{name}" if classname else name
        traceback_text = (node.text or "").strip()

        failures.append(
            FailureCase(
                test_name=test_name,
                error_type=node.attrib.get("type"),
                error_message=node.attrib.get("message"),
                traceback=traceback_text[:4000] if traceback_text else None,
                file_path=testcase.attrib.get("file"),
            )
        )

    return failures
