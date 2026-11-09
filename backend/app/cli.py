"""Server-free governance validation: python -m app.cli validate ARCHITECTURE.dsl."""

import argparse
import sys
from pathlib import Path

from app.exceptions import ArchitectureGovernanceError, ArchitectureParseError
from app.governance.service import validate_dsl


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser(
        "validate", help="Validate a Structurizr architecture"
    )
    validate.add_argument("architecture", type=Path, help="UTF-8 Structurizr .dsl file")
    validate.add_argument(
        "--rule-id", help="Evaluate only this enabled governance rule"
    )
    validate.add_argument(
        "--output", type=Path, help="Write JSON to this file instead of stdout"
    )
    validate.add_argument(
        "--fail-on-violations",
        action="store_true",
        help="Return exit code 1 if the architecture is non-compliant (default: exit 0 after successful evaluation)",
    )
    args = parser.parse_args(argv)

    try:
        if args.architecture.suffix.lower() != ".dsl":
            raise ArchitectureParseError("Only .dsl architecture files are supported.")
        dsl = args.architecture.read_text(encoding="utf-8")
        report = validate_dsl(dsl, args.architecture.name, rule_id=args.rule_id)
        payload = report.to_json() + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(payload, encoding="utf-8")
        else:
            sys.stdout.write(payload)
    except (ArchitectureGovernanceError, OSError, UnicodeError) as exc:
        print(f"Governance validation error: {exc}", file=sys.stderr)
        return 2

    return 1 if args.fail_on_violations and not report.compliant else 0


if __name__ == "__main__":
    raise SystemExit(main())
