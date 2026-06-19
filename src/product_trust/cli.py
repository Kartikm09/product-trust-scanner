"""CLI for Product Trust Scanner."""

from __future__ import annotations

import argparse
import json

from .llm import LLMConfigurationError, LLMRequestError, generate_text
from .scanner import load_json, scan_product


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan product ingredients and rank alternatives.")
    sub = parser.add_subparsers(dest="command", required=True)
    scan = sub.add_parser("scan")
    scan.add_argument("product_json")
    scan.add_argument("alternatives_json")
    scan.add_argument("--format", choices=["text", "json"], default="text")
    scan.add_argument("--llm", action="store_true", help="Add optional Kimi/ZenMux buyer guidance.")
    args = parser.parse_args()

    product = load_json(args.product_json)
    alternatives = load_json(args.alternatives_json)
    report = scan_product(product, alternatives)
    llm_analysis = _optional_llm_analysis(args.llm, product, alternatives, report)
    if args.format == "json":
        payload = report.to_dict()
        if llm_analysis:
            payload["llm_analysis"] = llm_analysis
        print(json.dumps(payload, indent=2))
        return

    print("Product Trust Scanner")
    print(f"Product: {report.product_name}")
    print(f"Score: {report.score}/100")
    print(f"Status: {report.status}")
    if report.flags:
        print("\nIngredient flags")
        for flag in report.flags:
            print(f"- {flag.ingredient}: {flag.note}")
    if report.preference_mismatches:
        print("\nPreference mismatches")
        for mismatch in report.preference_mismatches:
            print(f"- {mismatch}")
    print("\nAlternatives")
    for alt in report.alternatives:
        print(f"- {alt.name}: {alt.score}/100 ({alt.reason})")
    print(f"\n{report.disclaimer}")
    if llm_analysis:
        print("\nKimi Buyer Guidance")
        print(llm_analysis)


def _optional_llm_analysis(
    enabled: bool,
    product: dict[str, object],
    alternatives: list[dict[str, object]],
    report: object,
) -> str | None:
    if not enabled:
        return None
    prompt = (
        "Create consumer-friendly product comparison guidance from this transparent rules-based scan. "
        "Do not make medical, allergy, or safety guarantees.\n\n"
        f"PRODUCT:\n{json.dumps(product, indent=2)}\n\n"
        f"ALTERNATIVES:\n{json.dumps(alternatives, indent=2)}\n\n"
        f"SCAN REPORT:\n{json.dumps(report.to_dict(), indent=2)}\n\n"
        "Return: 1) plain-English label explanation, 2) preference match/mismatch summary, "
        "3) ranked alternative buying guide, 4) questions a user should verify manually. "
        "Keep the full answer under 350 words with compact bullets."
    )
    try:
        return generate_text(
            prompt,
            system="You are a consumer product research assistant. You do not provide medical advice.",
            max_tokens=6000,
        )
    except (LLMConfigurationError, LLMRequestError) as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    main()
