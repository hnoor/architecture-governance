"""Offline tests: no API key, model request or internet required."""

from __future__ import annotations

import copy
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.ai.cli import main
from app.ai.providers import AnthropicProvider, OpenAIProvider
from app.ai.service import (
    RemediationError,
    _targets,
    _validate_ai_response,
    analyse,
    render_markdown,
)


# Build a failing report with two violations as input to remediation tests.
def failing_report():
    return {
        "schema_version": "1.0",
        "architecture_file": "workspace.dsl",
        "status": "FAIL",
        "compliant": False,
        "summary": {
            "rules_evaluated": 10,
            "rules_passed": 8,
            "rules_failed": 2,
            "violation_count": 2,
        },
        "rule_results": [
            {
                "rule_id": "ARCH-001",
                "status": "FAIL",
                "severity": "HIGH",
                "violation_count": 1,
                "violations": [
                    {
                        "rule_id": "ARCH-001",
                        "name": "Direct UI to Database",
                        "source": {"id": "ui", "name": "PosUi"},
                        "target": {"id": "db", "name": "InventoryDatabase"},
                        "severity": "HIGH",
                        "message": "Direct UI to Database relationship is prohibited.",
                    }
                ],
            },
            {
                "rule_id": "ARCH-005",
                "status": "FAIL",
                "severity": "HIGH",
                "violation_count": 1,
                "violations": [
                    {
                        "rule_id": "ARCH-005",
                        "name": "Direct API to Database",
                        "source": {"id": "api", "name": "ShopApi"},
                        "target": {"id": "db", "name": "InventoryDatabase"},
                        "severity": "HIGH",
                        "message": "Direct API to Database relationship is prohibited.",
                    }
                ],
            },
        ],
    }


# Encode a sample recommendation response for the stub provider.
def model_json():
    return json.dumps(
        {
            "recommendations": [
                {
                    "rule_id": "ARCH-001",
                    "violation_index": 0,
                    "explanation": "UI bypasses layers.",
                    "suggested_changes": [
                        "Remove direct UI-to-DB call.",
                        "Use the existing API path.",
                    ],
                    "rationale": "Separates user interface from persistence.",
                },
                {
                    "rule_id": "ARCH-005",
                    "violation_index": 0,
                    "explanation": "API bypasses service/persistence boundary.",
                    "suggested_changes": ["Route access through InventoryService."],
                    "rationale": "Preserves the intended layering.",
                },
            ]
        }
    )


# Returns controlled completion text so tests can exercise remediation without network access.
class StubProvider:
    # Store the canned response and start the provider call count at zero.
    def __init__(self, text: str):
        self.text = text
        self.calls = 0

    # Record the call, check the prompts, and return the canned provider response.
    def complete(self, system_prompt, user_prompt):
        self.calls += 1
        assert "authoritative" in system_prompt.lower()
        assert "ARCH-001" in user_prompt
        return self.text


# Checks advisory generation, validation, and fallback behavior independently of live
# providers.
class RemediationTests(unittest.TestCase):
    # Check that both violations receive advice and the authoritative report stays unchanged.
    def test_produces_two_advisory_recommendations_without_mutating_report(self):
        report = failing_report()
        before = copy.deepcopy(report)
        provider = StubProvider(model_json())
        result = analyse(
            report, provider=provider, provider_name="openai", model="test-model"
        )
        self.assertEqual(result["status"], "generated")
        self.assertEqual(result["governance_status"], "FAIL")
        self.assertEqual(len(result["recommendations"]), 2)
        self.assertEqual(provider.calls, 1)
        self.assertEqual(report, before)
        self.assertNotIn("compliant", result)
        self.assertNotIn("rule_results", result)

    # A passing report must not trigger a provider call.
    def test_compliant_report_skips_model(self):
        report = failing_report()
        report["status"], report["compliant"] = "PASS", True
        report["rule_results"] = []
        provider = StubProvider(model_json())
        result = analyse(report, provider=provider)
        self.assertEqual(result["status"], "skipped")
        self.assertEqual(provider.calls, 0)

    # Missing provider configuration must leave the governance decision intact.
    def test_unconfigured_provider_does_not_stop_gate(self):
        result = analyse(failing_report(), provider=None)
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["recommendations"], [])

    # Reject advice that refers to a rule absent from the report.
    def test_rejects_hallucinated_rule(self):
        data = json.loads(model_json())
        data["recommendations"][0]["rule_id"] = "ARCH-999"
        with self.assertRaises(RemediationError):
            _validate_ai_response(json.dumps(data), _targets(failing_report()))

    # Reject advice whose index does not identify an input violation.
    def test_rejects_incorrect_violation_index(self):
        data = json.loads(model_json())
        data["recommendations"][0]["violation_index"] = 10
        with self.assertRaises(RemediationError):
            _validate_ai_response(json.dumps(data), _targets(failing_report()))

    # Reject a response that omits advice for a requested violation.
    def test_rejects_incomplete_recommendations(self):
        data = json.loads(model_json())
        data["recommendations"].pop()
        with self.assertRaises(RemediationError):
            _validate_ai_response(json.dumps(data), _targets(failing_report()))

    # Malformed provider output should mark advice unavailable rather than alter the gate.
    def test_invalid_provider_response_keeps_ai_unavailable(self):
        result = analyse(failing_report(), provider=StubProvider("not json"))
        self.assertEqual(result["status"], "unavailable")

    # Untrusted recommendation text must render as text rather than HTML or Markdown markup.
    def test_markdown_escapes_untrusted_html_and_markdown(self):
        data = json.loads(model_json())
        data["recommendations"][0]["explanation"] = (
            "<script>alert(1)</script> | heading"
        )
        result = analyse(failing_report(), provider=StubProvider(json.dumps(data)))
        markdown = render_markdown(result)
        self.assertNotIn("<script>", markdown)
        self.assertIn("&lt;script&gt;", markdown)
        self.assertIn("ARCH-001", markdown)

    # Contradictory compliance fields must prevent advice generation.
    def test_rejects_inconsistent_governance_report(self):
        report = failing_report()
        report["compliant"] = True
        with self.assertRaises(RemediationError):
            analyse(report, provider=None)

    # With the provider disabled, the CLI must still write JSON and Markdown artifacts.
    def test_offline_cli_produces_two_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report_file = root / "report.json"
            report_file.write_text(json.dumps(failing_report()), encoding="utf-8")
            output_json = root / "ai.json"
            output_md = root / "ai.md"
            with patch.dict(os.environ, {"AI_PROVIDER": "disabled"}):
                code = main(
                    [
                        "--report",
                        str(report_file),
                        "--output-json",
                        str(output_json),
                        "--output-md",
                        str(output_md),
                    ]
                )
            self.assertEqual(code, 0)
            self.assertEqual(
                json.loads(output_json.read_text())["status"], "unavailable"
            )
            self.assertIn("AI-assisted", output_md.read_text())


# Checks how provider adapters extract text from mocked API responses.
class ProviderResponseTests(unittest.TestCase):
    # Feed a mocked Responses API payload to the adapter and check the extracted text.
    def test_openai_response_extraction(self):
        response = {
            "output": [
                {
                    "type": "message",
                    "content": [{"type": "output_text", "text": model_json()}],
                }
            ]
        }
        with patch("app.ai.providers._post_json", return_value=response) as post:
            output = OpenAIProvider(api_key="dummy", model="test").complete(
                "system", "user"
            )
            self.assertEqual(json.loads(output), json.loads(model_json()))
            self.assertEqual(
                post.call_args[0][0], "https://api.openai.com/v1/responses"
            )

    # Feed a mocked Messages API payload to the adapter and check the extracted text.
    def test_anthropic_response_extraction(self):
        response = {"content": [{"type": "text", "text": model_json()}]}
        with patch("app.ai.providers._post_json", return_value=response) as post:
            output = AnthropicProvider(api_key="dummy", model="test").complete(
                "system", "user"
            )
            self.assertEqual(json.loads(output), json.loads(model_json()))
            self.assertEqual(
                post.call_args[0][0], "https://api.anthropic.com/v1/messages"
            )


if __name__ == "__main__":
    unittest.main()
