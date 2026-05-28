import json
from pathlib import Path

from sdd_governance_engine.cli.main import main


EXAMPLES_DIR = Path(__file__).parents[2] / "examples"


def test_cli_explain_known_rule(capsys) -> None:
    exit_code = main(["explain", "missing_api_endpoint_method"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "# missing_api_endpoint_method" in captured.out
    assert "minimum_profile" in captured.out


def test_cli_explain_unknown_rule(capsys) -> None:
    exit_code = main(["explain", "unknown_rule"])
    captured = capsys.readouterr()

    assert exit_code == 2
    assert "Unknown rule code: unknown_rule" in captured.err


def test_cli_explain_json(capsys) -> None:
    exit_code = main(["explain", "missing_api_endpoint_method", "--format", "json"])
    captured = capsys.readouterr()
    payload = json.loads(captured.out)

    assert exit_code == 0
    assert payload["code"] == "missing_api_endpoint_method"
    assert payload["score_area"] == "structure"


def test_cli_validate_missing_file_is_usage_error(capsys) -> None:
    exit_code = main(["validate", "examples/does-not-exist.sdd.yaml"])
    captured = capsys.readouterr()

    assert exit_code == 2
    assert "Spec file not found" in captured.err
    assert "Check the path" in captured.err


def test_cli_validate_malformed_yaml_is_usage_error(capsys) -> None:
    fixture = EXAMPLES_DIR / "real-world" / "malformed-enterprise-yaml.sdd.yaml"

    exit_code = main(["validate", str(fixture)])
    captured = capsys.readouterr()

    assert exit_code == 2
    assert "Invalid YAML" in captured.err
    assert "line" in captured.err


def test_cli_score_outputs_quality_score(capsys) -> None:
    fixture = EXAMPLES_DIR / "payment-api.sdd.yaml"

    exit_code = main(["score", str(fixture)])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Quality Score: 100/100" in captured.out
    assert "Penalties:" in captured.out
    assert "- none" in captured.out


def test_cli_score_json(capsys) -> None:
    fixture = EXAMPLES_DIR / "payment-api.sdd.yaml"

    exit_code = main(["score", str(fixture), "--format", "json"])
    captured = capsys.readouterr()
    payload = json.loads(captured.out)

    assert exit_code == 0
    assert payload["quality_score"] == 100
    assert payload["gate"] == "APPROVED"


def test_cli_validate_report_dir_writes_report(tmp_path, capsys) -> None:
    fixture = EXAMPLES_DIR / "payment-api.sdd.yaml"

    exit_code = main(["validate", str(fixture), "--report-dir", str(tmp_path)])
    captured = capsys.readouterr()
    output_path = tmp_path / "payment-api.sdd.sdd-report.md"

    assert exit_code == 0
    assert captured.out == ""
    assert output_path.exists()
    assert "Relatorio de Revisao SDD" in output_path.read_text(encoding="utf-8")


def test_cli_validate_report_dir_writes_sarif_report(tmp_path, capsys) -> None:
    fixture = EXAMPLES_DIR / "invalid-api-structure.sdd.json"

    exit_code = main(["validate", str(fixture), "--format", "sarif", "--report-dir", str(tmp_path)])
    captured = capsys.readouterr()
    output_path = tmp_path / "invalid-api-structure.sdd.sdd-report.sarif"
    payload = json.loads(output_path.read_text(encoding="utf-8"))

    assert exit_code == 1
    assert captured.out == ""
    assert payload["version"] == "2.1.0"
    assert payload["runs"][0]["results"]


def test_cli_validate_rejects_output_and_report_dir(tmp_path, capsys) -> None:
    fixture = EXAMPLES_DIR / "payment-api.sdd.yaml"

    exit_code = main(
        [
            "validate",
            str(fixture),
            "--output",
            str(tmp_path / "report.md"),
            "--report-dir",
            str(tmp_path),
        ]
    )
    captured = capsys.readouterr()

    assert exit_code == 2
    assert "Use either --output or --report-dir" in captured.err


def test_cli_strict_exit_codes_return_three_for_warnings(tmp_path, capsys) -> None:
    source = (EXAMPLES_DIR / "payment-api.sdd.yaml").read_text(encoding="utf-8")
    fixture = tmp_path / "warning-api.sdd.yaml"
    fixture.write_text(source.replace("deterministic processing result.", "geralmente fast."), encoding="utf-8")

    exit_code = main(["validate", str(fixture), "--strict-exit-codes"])
    captured = capsys.readouterr()

    assert exit_code == 3
    assert "APPROVED_WITH_WARNINGS" in captured.out
