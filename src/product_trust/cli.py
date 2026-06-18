"""CLI for Product Trust Scanner."""

from __future__ import annotations

import argparse
import json

from .scanner import load_json, scan_product


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan product ingredients and rank alternatives.")
    sub = parser.add_subparsers(dest="command", required=True)
    scan = sub.add_parser("scan")
    scan.add_argument("product_json")
    scan.add_argument("alternatives_json")
    scan.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args()

    report = scan_product(load_json(args.product_json), load_json(args.alternatives_json))
    if args.format == "json":
        print(json.dumps(report.to_dict(), indent=2))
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


if __name__ == "__main__":
    main()

