#!/usr/bin/env python3
"""CLI entry point for the reproducible code-review benchmark."""

import argparse
import json

from evaluation import run_evaluation


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    args = parser.parse_args()
    metrics = run_evaluation()
    if args.json:
        print(json.dumps(metrics, indent=2))
    else:
        print(f"Cases: {metrics['cases']}")
        print(f"Precision: {metrics['precision']:.3f}")
        print(f"Recall:    {metrics['recall']:.3f}")
        print(f"F1:        {metrics['f1']:.3f}")
        print(f"Case acc.: {metrics['case_accuracy']:.3f}")
        for row in metrics["results"]:
            status = "PASS" if row["passed"] else "FAIL"
            print(f"{status} {row['id']}: expected={row['expected']} predicted={row['predicted']}")


if __name__ == "__main__":
    main()
