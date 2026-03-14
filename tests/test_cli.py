from pathlib import Path

from ci_reporter.cli import triage

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_DATA_DIR = PROJECT_ROOT / "sample_data"


def test_cli_generates_output_files(tmp_path):
    out_dir = tmp_path / "outputs"

    triage(
        logs=str(SAMPLE_DATA_DIR / "test.log"),
        junit=str(SAMPLE_DATA_DIR / "junit.xml"),
        out=str(out_dir),
        skip_llm=True,
    )

    assert Path(out_dir, "failure_report.json").exists()
    assert Path(out_dir, "failure_report.md").exists()
