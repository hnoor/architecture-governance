import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.cli import main
from app.main import app

ROOT = Path(__file__).resolve().parents[2]


# Incomplete invocations must print usage and exit with code 2.
@pytest.mark.parametrize("args", [[], ["architecture/workspace0.dsl"], ["validate"]])
def test_cli_requires_validate_and_architecture(args, capsys):
    with pytest.raises(SystemExit) as exc:
        main(args)
    assert exc.value.code == 2
    assert "usage:" in capsys.readouterr().err


# Compare the CLI report and exit code with JSON and upload endpoint results for the same
# fixture.
@pytest.mark.parametrize(
    ("filename", "rule_id", "exit_code"),
    [
        ("workspace0.dsl", None, 0),
        ("workspace5.dsl", None, 1),
        ("workspace5.dsl", "ARCH-001", 0),
        ("workspace5.dsl", "arch-005", 1),
    ],
)
def test_cli_matches_both_api_endpoints(filename, rule_id, exit_code, capsys):
    path = ROOT / "architecture" / filename
    args = [str(path)]
    params = {}
    if rule_id:
        args.extend(["--rule-id", rule_id])
        params["rule_id"] = rule_id
    assert main(["validate", *args]) == exit_code
    captured = capsys.readouterr()
    assert captured.err == ""
    report = json.loads(captured.out)
    assert report.pop("generated_at")
    with TestClient(app) as client:
        responses = [
            client.post(
                "/api/governance/validate",
                params=params,
                json={
                    "architecture_file": filename,
                    "dsl": path.read_text(encoding="utf-8"),
                },
            ),
            client.post(
                "/api/governance/validate-file",
                params=params,
                files={"file": (filename, path.read_bytes(), "text/plain")},
            ),
        ]
    # Compare both API reports against CLI output after excluding timestamps.
    for response in responses:
        assert response.status_code == 200
        expected = response.json()
        assert expected.pop("generated_at")
        assert report == expected


# Empty, malformed, or non-UTF-8 DSL must produce a CLI error instead of a JSON report.
@pytest.mark.parametrize("content", [b"", b"invalid DSL", b"workspace {", b"\xff"])
def test_cli_invalid_input(content, tmp_path, capsys):
    path = tmp_path / "invalid.dsl"
    path.write_bytes(content)
    assert main(["validate", str(path)]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Governance validation error:" in captured.err


# Exercise invalid paths, rule selection, and output handling; expect stderr and exit code 2.
@pytest.mark.parametrize(
    "case", ["missing", "directory", "extension", "unknown_rule", "output"]
)
def test_cli_errors(case, tmp_path, capsys):
    args = [str(ROOT / "architecture/workspace0.dsl")]
    if case == "missing":
        args = [str(tmp_path / "missing.dsl")]
    elif case == "directory":
        path = tmp_path / "directory.dsl"
        path.mkdir()
        args = [str(path)]
    elif case == "extension":
        args = [str(tmp_path / "input.txt")]
    elif case == "unknown_rule":
        args.extend(["--rule-id", "ARCH-999"])
    else:
        # A file cannot serve as the output directory.
        blocked = tmp_path / "blocked"
        blocked.write_text("not a directory", encoding="utf-8")
        args.extend(["--output", str(blocked / "report.json")])
    assert main(["validate", *args]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err


# Create missing nested output directories
# for both PASS and FAIL reports.
@pytest.mark.parametrize(
    ("filename", "exit_code"),
    [
        ("workspace0.dsl", 0),
        ("workspace5.dsl", 1),
    ],
)
def test_cli_creates_output_directories(filename, exit_code, tmp_path, capsys):
    output = tmp_path / "reports" / "nested" / "report.json"

    assert not output.parent.exists()

    assert (
        main(
            [
                "validate",
                str(ROOT / "architecture" / filename),
                "--output",
                str(output),
            ]
        )
        == exit_code
    )

    report = json.loads(output.read_text(encoding="utf-8"))

    assert report["architecture_file"] == filename
    assert report["compliant"] is (exit_code == 0)
    assert report["status"] == ("PASS" if exit_code == 0 else "FAIL")

    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


# Run the CLI as a subprocess and check its exit status and saved JSON report.
@pytest.mark.parametrize(
    ("filename", "exit_code"), [("workspace0.dsl", 0), ("workspace5.dsl", 1)]
)
def test_module_entry_point_writes_report(filename, exit_code, tmp_path):
    output = tmp_path / "report.json"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "app.cli",
            "validate",
            str(ROOT / "architecture" / filename),
            "--output",
            str(output),
        ],
        cwd=tmp_path,
        env={**os.environ, "PYTHONPATH": str(ROOT / "backend")},
        capture_output=True,
        text=True,
    )
    assert result.returncode == exit_code, result.stderr
    assert result.stdout == ""
    assert result.stderr == ""
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["architecture_file"] == filename
    assert report["compliant"] is (exit_code == 0)
