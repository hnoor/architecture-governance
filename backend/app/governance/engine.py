from dataclasses import dataclass

from app.architecture.models import Architecture
from app.governance.models import (
    GovernanceReport,
    RuleResult,
)

from app.governance.rules.arch_001 import check_arch_001
from app.governance.rules.arch_002 import check_arch_002  
from app.governance.rules.arch_003 import check_arch_003
from app.governance.rules.arch_004 import check_arch_004
from app.governance.rules.arch_005 import check_arch_005
from app.governance.rules.arch_006 import check_arch_006   
from app.governance.rules.arch_007 import check_arch_007
from app.governance.rules.arch_008 import check_arch_008 
from app.governance.rules.arch_009 import check_arch_009
from app.governance.rules.arch_010 import check_arch_010

class GovernanceEngine:
    """
    Executes deterministic architecture governance rules.
    """

    def validate(
        self,
        architecture: Architecture,
        architecture_file: str = "unknown",
    ) -> GovernanceReport:

        rule_results: list[RuleResult] = []

        # ---------------------------------------------------------
        # ARCH-001
        # ---------------------------------------------------------

        arch_001_violations = check_arch_001(architecture)

        arch_001_status = (
            "PASS"
            if not arch_001_violations
            else "FAIL"
        )

        rule_results.append(
            RuleResult(
                rule_id="ARCH-001",
                status=arch_001_status,
                severity="HIGH",
                violations=arch_001_violations,
            )
        )

        # ---------------------------------------------------------
        # ARCH-002
        # ---------------------------------------------------------

        arch_002_violations = check_arch_002(architecture)

        arch_002_status = (
            "PASS"
            if not arch_002_violations
            else "FAIL"
        )

        rule_results.append(
            RuleResult(
                rule_id="ARCH-002",
                status=arch_002_status,
                severity="HIGH",
                violations=arch_002_violations,
            )
        )

        # ---------------------------------------------------------
        # ARCH-003
        # ---------------------------------------------------------

        arch_003_violations = check_arch_003(architecture)

        arch_003_status = (
            "PASS"
            if not arch_003_violations
            else "FAIL"
        )

        rule_results.append(
            RuleResult(
                rule_id="ARCH-003",
                status=arch_003_status,
                severity="MEDIUM",
                violations=arch_003_violations,
            )
        )

        # ---------------------------------------------------------
        # ARCH-004
        # ---------------------------------------------------------

        arch_004_violations = check_arch_004(architecture)

        arch_004_status = (
            "PASS"
            if not arch_004_violations
            else "FAIL"
        )

        rule_results.append(
            RuleResult(
                rule_id="ARCH-004",
                status=arch_004_status,
                severity="HIGH",
                violations=arch_004_violations,
            )
        )

        # ---------------------------------------------------------
        # ARCH-005  
        # ---------------------------------------------------------

        arch_005_violations = check_arch_005(architecture)  

        arch_005_status = (
            "PASS"
            if not arch_005_violations
            else "FAIL"
        )

        rule_results.append(
            RuleResult(
                rule_id="ARCH-005",
                status=arch_005_status,
                severity="HIGH",
                violations=arch_005_violations,
            )
        )

        # ---------------------------------------------------------
        # ARCH-006
        # ---------------------------------------------------------

        arch_006_violations = check_arch_006(architecture)

        arch_006_status = (
            "PASS"
            if not arch_006_violations
            else "FAIL"
        )

        rule_results.append(
            RuleResult(
                rule_id="ARCH-006",
                status=arch_006_status,
                severity="MEDIUM",
                violations=arch_006_violations,
            )
        )

        # ---------------------------------------------------------
        # ARCH-007
        # ---------------------------------------------------------

        arch_007_violations = check_arch_007(architecture)   

        arch_007_status = (
            "PASS"
            if not arch_007_violations
            else "FAIL"
        )

        rule_results.append(
            RuleResult(
                rule_id="ARCH-007",
                status=arch_007_status,
                severity="HIGH",
                violations=arch_007_violations,
            )
        )

        # ---------------------------------------------------------
        # ARCH-008
        # ---------------------------------------------------------

        arch_008_violations = check_arch_008(architecture)

        arch_008_status = (
            "PASS"
            if not arch_008_violations
            else "FAIL"
        )

        rule_results.append(
            RuleResult(
                rule_id="ARCH-008",
                status=arch_008_status,
                severity="MEDIUM",
                violations=arch_008_violations,
            )
        )

        # ---------------------------------------------------------
        # ARCH-009
        # ---------------------------------------------------------

        arch_009_violations = check_arch_009(architecture)

        arch_009_status = (
            "PASS"
            if not arch_009_violations
            else "FAIL"
        )

        rule_results.append(
            RuleResult(
                rule_id="ARCH-009",
                status=arch_009_status,
                severity="HIGH",
                violations=arch_009_violations,
            )
        )

        # ---------------------------------------------------------
        # ARCH-010
        # ---------------------------------------------------------

        arch_010_violations = check_arch_010(architecture)

        arch_010_status = (
            "PASS"
            if not arch_010_violations
            else "FAIL"
        )

        rule_results.append(
            RuleResult(
                rule_id="ARCH-010",
                status=arch_010_status,
                severity="HIGH",
                violations=arch_010_violations,
            )
        )


        # ---------------------------------------------------------
        # Calculate report summary
        # ---------------------------------------------------------

        rules_evaluated = len(rule_results)

        rules_passed = sum(
            1
            for rule in rule_results
            if rule.passed
        )

        rules_failed = (
            rules_evaluated - rules_passed
        )

        overall_status = (
            "PASS"
            if rules_failed == 0
            else "FAIL"
        )

        return GovernanceReport(
            architecture_file=architecture_file,
            status=overall_status,

            rules_evaluated=rules_evaluated,
            rules_passed=rules_passed,
            rules_failed=rules_failed,

            rule_results=rule_results,
        )