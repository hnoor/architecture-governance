from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from .providers import AnthropicProvider, OpenAIProvider
from .service import analyse, render_markdown


# Read the selected provider's credentials and model from the environment; leave the provider
# unset if either is missing.
def _provider_from_environment(name: str):
    timeout = int(os.environ.get("AI_TIMEOUT_SECONDS", "30"))
    if name == "openai":
        key = os.environ.get("OPENAI_API_KEY", "")
        model = os.environ.get("OPENAI_MODEL", "")
        if key and model:
            return OpenAIProvider(api_key=key, model=model, timeout=timeout), model
        return None, model
    if name == "anthropic":
        key = os.environ.get("ANTHROPIC_API_KEY", "")
        model = os.environ.get("ANTHROPIC_MODEL", "")
        if key and model:
            return AnthropicProvider(api_key=key, model=model, timeout=timeout), model
        return None, model
    return None, ""


# Read a governance report and write advisory JSON and Markdown; return 2 if inputs or outputs
# cannot be processed.
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Produce advisory AI remediation from a governance report"
    )
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument(
        "--dsl", type=Path, help="Optional DSL context; consider provider data policy"
    )
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--output-md", required=True, type=Path)
    parser.add_argument("--append-job-summary", action="store_true")
    parser.add_argument(
        "--provider",
        choices=["disabled", "openai", "anthropic"],
        default=os.environ.get("AI_PROVIDER", "disabled").lower(),
    )
    args = parser.parse_args(argv)

    try:
        with args.report.open(encoding="utf-8") as file:
            report = json.load(file)
        if not isinstance(report, dict):
            raise ValueError("report must be a JSON object")
        dsl = args.dsl.read_text(encoding="utf-8") if args.dsl else None
        provider, model = _provider_from_environment(args.provider)
        result = analyse(
            report,
            provider=provider,
            provider_name=args.provider,
            model=model,
            dsl=dsl,
        )
        args.output_json.parent.mkdir(parents=True, exist_ok=True)
        args.output_md.parent.mkdir(parents=True, exist_ok=True)
        args.output_json.write_text(
            json.dumps(result, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        markdown = render_markdown(result)
        args.output_md.write_text(markdown + "\n", encoding="utf-8")
        if args.append_job_summary:
            summary_file = os.environ.get("GITHUB_STEP_SUMMARY")
            if summary_file:
                with open(summary_file, "a", encoding="utf-8") as output:
                    output.write("\n" + markdown + "\n")
        print(f"AI remediation status: {result['status']} (provider: {args.provider})")
        print(f"Saved {args.output_json} and {args.output_md}")
        return 0
    except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
        print(
            f"AI remediation could not read/process its inputs: {type(exc).__name__}",
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
