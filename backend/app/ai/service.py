from __future__ import annotations

import hashlib
import html
import json
import logging
import re
from datetime import datetime, timezone
from typing import Any

from .prompts import SYSTEM_PROMPT, make_user_prompt
from .providers import AIProvider

MAX_VIOLATIONS = 20


# The governance input or the model output is not usable.
class RemediationError(ValueError):
    """The governance input or the model output is not usable."""


# Hash canonical JSON so reports with different key ordering have the same digest.
def _report_digest(report: dict) -> str:
    data = json.dumps(report, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


# Validate the report and collect failed violations with their rule IDs and positions.
def _targets(report: dict) -> list[dict]:
    if report.get("schema_version") != "1.0":
        raise RemediationError("Expected GovernanceReport schema_version 1.0")
    if report.get("status") not in {"PASS", "FAIL"}:
        raise RemediationError("Invalid governance status")
    if report.get("compliant") is not (report["status"] == "PASS"):
        raise RemediationError("Governance status and compliant disagree")
    rules = report.get("rule_results")
    if not isinstance(rules, list):
        raise RemediationError("rule_results must be a list")
    items = []
    # Collect remediation targets only from failed rules.
    for rule in rules:
        if not isinstance(rule, dict):
            raise RemediationError("Malformed rule result")
        if rule.get("status") != "FAIL":
            continue
        rule_id = rule.get("rule_id")
        violations = rule.get("violations")
        if not isinstance(rule_id, str) or not isinstance(violations, list):
            raise RemediationError("Malformed failing rule")
        # Keep the violation index so advice can be traced to the original finding.
        for idx, violation in enumerate(violations):
            if not isinstance(violation, dict):
                raise RemediationError("Malformed violation")
            items.append(
                {
                    "rule_id": rule_id,
                    "violation_index": idx,
                    "severity": violation.get("severity", rule.get("severity")),
                    "violation_name": violation.get("name", ""),
                    "source": violation.get("source"),
                    "target": violation.get("target"),
                    "message": violation.get("message", ""),
                }
            )
    if report["status"] == "FAIL" and not items:
        raise RemediationError("Failed report contains no violations")
    return items


# Reject blank or non-string fields and return trimmed text within the length limit.
def _string(value: Any, field: str, *, max_len: int = 2500) -> str:
    if not isinstance(value, str) or not value.strip():
        raise RemediationError(f"Invalid AI field: {field}")
    return value.strip()[:max_len]


# Match recommendations to the requested violations and reject missing or unexpected entries.
def _validate_ai_response(text: str, targets: list[dict]) -> list[dict]:
    try:
        decoded = json.loads(text)
    except (ValueError, TypeError) as exc:
        raise RemediationError("AI returned invalid JSON") from exc
    if not isinstance(decoded, dict) or not isinstance(
        decoded.get("recommendations"), list
    ):
        raise RemediationError("AI response must contain recommendations array")
    expected = {(t["rule_id"], t["violation_index"]) for t in targets}
    result_by_key = {}
    # Validate each recommendation against the expected rule and violation index.
    for rec in decoded["recommendations"]:
        if not isinstance(rec, dict):
            raise RemediationError("Malformed AI recommendation")
        rule_id = rec.get("rule_id")
        index = rec.get("violation_index")
        if not isinstance(rule_id, str) or type(index) is not int:
            raise RemediationError("Invalid rule_id or violation_index")
        key = (rule_id, index)
        if key not in expected:
            raise RemediationError(
                "AI recommendation refers to an unreported violation"
            )
        if key in result_by_key:
            raise RemediationError("Duplicate AI recommendation")
        changes = rec.get("suggested_changes")
        if not isinstance(changes, list) or not 1 <= len(changes) <= 5:
            raise RemediationError("suggested_changes must contain 1–5 items")
        result_by_key[key] = {
            "rule_id": rule_id,
            "violation_index": index,
            "explanation": _string(rec.get("explanation"), "explanation"),
            "suggested_changes": [
                _string(c, "suggested_changes", max_len=800) for c in changes
            ],
            "rationale": _string(rec.get("rationale"), "rationale"),
        }
    if set(result_by_key) != expected:
        raise RemediationError("AI returned incomplete recommendations")
    return [result_by_key[(t["rule_id"], t["violation_index"])] for t in targets]


# Request advice for eligible violations without changing the report; record when advice is
# unavailable.
def analyse(
    report: dict,
    *,
    provider: AIProvider | None,
    provider_name: str = "disabled",
    model: str = "",
    dsl: str | None = None,
) -> dict:
    """Never mutate the input report or delegate the compliance decision to AI."""
    targets = _targets(report)
    result = {
        "schema_version": "1.0",
        "kind": "ai_remediation",
        "status": "unavailable",
        "provider": provider_name,
        "model": model or None,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "governance_report_sha256": _report_digest(report),
        "architecture_file": report.get("architecture_file"),
        "governance_status": report["status"],
        "total_violations": len(targets),
        "analyzed_violations": min(len(targets), MAX_VIOLATIONS),
        "recommendations": [],
        "note": None,
    }

    if report["compliant"]:
        result.update(
            status="skipped", note="Architecture is compliant; no remediation needed."
        )
        return result

    if provider is None:
        result["note"] = (
            "AI provider not configured; deterministic governance remains authoritative."
        )
        return result

    selected = targets[:MAX_VIOLATIONS]
    try:
        raw = provider.complete(SYSTEM_PROMPT, make_user_prompt(report, selected, dsl))
        recs = _validate_ai_response(raw, selected)
    except Exception as exc:
        logging.getLogger(__name__).warning(
            "AI remediation unavailable: %s", type(exc).__name__
        )
        result["note"] = (
            "AI recommendations unavailable; see CI logs for an error category."
        )
        return result

    result.update(status="generated", recommendations=recs)
    if len(targets) > MAX_VIOLATIONS:
        result["note"] = f"Only the first {MAX_VIOLATIONS} violations were analysed."
    return result


_MD_SPECIAL = re.compile(r"([\\`*_{}\[\]()#+!|>])")


# Limit and escape untrusted text so it displays literally in the Markdown report.
def _md(value: Any, max_len: int = 1200) -> str:
    """Render model-originated text as plain Markdown-safe text."""
    value = html.escape(str(value or "")[:max_len], quote=True)
    value = " ".join(value.split())
    return _MD_SPECIAL.sub(r"\\\1", value)


# Format the advisory status and recommendations into a Markdown summary.
def render_markdown(result: dict) -> str:
    lines = [
        "## AI-assisted architectural remediation",
        "",
        "> Advisory suggestions only. The deterministic governance report determines CI status.",
        "",
    ]
    if result.get("status") != "generated":
        lines.append(f"**AI status:** {_md(result.get('status', 'unavailable'))}.")
        lines.append("")
        lines.append(_md(result.get("note", "No recommendations available.")))
        lines.append("")
        return "\n".join(lines)
    lines.append(
        f"**Provider:** {_md(result.get('provider'))} · "
        f"**Model:** {_md(result.get('model'))}"
    )
    lines.append("")
    # Render a separate Markdown entry for each recommendation.
    for rec in result["recommendations"]:
        rule_id = _md(rec["rule_id"])
        number = int(rec["violation_index"]) + 1
        lines += [
            f"### {rule_id} — violation {number}",
            "",
            "**Explanation:** " + _md(rec["explanation"]),
            "",
            "**Suggested changes:**",
            "",
        ]
        lines += ["- " + _md(change) for change in rec["suggested_changes"]]
        lines += ["", "**Rationale:** " + _md(rec["rationale"]), ""]
    if result.get("note"):
        lines += ["", _md(result["note"]), ""]
    return "\n".join(lines)
