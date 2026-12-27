"""Small, versioned benchmark for the deterministic review pipeline.

The benchmark is intentionally self-contained so it can run in CI without a
GPU, network access, or a downloaded language model.
"""

from typing import Any, Dict, List

BENCHMARK: List[Dict[str, Any]] = [
    {"id": "bug-none", "code": "def f(value):\n    return value == None\n", "filename": "case.py", "analysis_types": ["Bug Detection"], "expected": ["Use identity comparison with None"]},
    {"id": "bug-bare-except", "code": "try:\n    run()\nexcept:\n    pass\n", "filename": "case.py", "analysis_types": ["Bug Detection"], "expected": ["Bare except clause"]},
    {"id": "bug-empty-function", "code": "def not_implemented():\n    pass\n", "filename": "case.py", "analysis_types": ["Bug Detection"], "expected": ["Empty function definition"]},
    {"id": "bug-clean", "code": "def add(left, right):\n    return left + right\n", "filename": "case.py", "analysis_types": ["Bug Detection"], "expected": []},
    {"id": "security-eval", "code": "value = eval(user_input)\n", "filename": "case.py", "analysis_types": ["Security Scan"], "expected": ["Use of eval() function"]},
    {"id": "security-password", "code": "password = 'do-not-commit-this'\n", "filename": "case.py", "analysis_types": ["Security Scan"], "expected": ["Hardcoded password"]},
    {"id": "security-pickle", "code": "payload = pickle.loads(data)\n", "filename": "case.py", "analysis_types": ["Security Scan"], "expected": ["Use of pickle.loads()"]},
    {"id": "security-clean", "code": "from os import environ\nsecret = environ.get('APP_SECRET')\n", "filename": "case.py", "analysis_types": ["Security Scan"], "expected": []},
    {"id": "style-long-line", "code": "message = 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'\n", "filename": "case.py", "analysis_types": ["Style Check"], "expected": ["Line too long"]},
    {"id": "quality-magic-number", "code": "def retry():\n    return 1000\n", "filename": "case.py", "analysis_types": ["Code Quality"], "expected": ["Magic numbers detected"]},
    {"id": "syntax-invalid", "code": "def broken(:\n    pass\n", "filename": "case.py", "analysis_types": ["Bug Detection"], "expected": ["Syntax error"]},
]


def _f1(precision: float, recall: float) -> float:
    return 2 * precision * recall / (precision + recall) if precision + recall else 0.0


def run_evaluation(reviewer=None) -> Dict[str, Any]:
    """Run the benchmark and return JSON-serializable aggregate metrics."""
    if reviewer is None:
        from code_reviewer import CodeReviewer
        reviewer = CodeReviewer(enable_ai_model=False)

    rows = []
    tp = fp = fn = 0
    for case in BENCHMARK:
        result = reviewer.analyze_code(case["code"], case["filename"], case["analysis_types"])
        predicted = sorted({issue["title"] for issue in result["issues"]})
        expected = sorted(set(case["expected"]))
        predicted_set, expected_set = set(predicted), set(expected)
        case_tp = len(predicted_set & expected_set)
        case_fp = len(predicted_set - expected_set)
        case_fn = len(expected_set - predicted_set)
        tp += case_tp; fp += case_fp; fn += case_fn
        rows.append({"id": case["id"], "expected": expected, "predicted": predicted,
                     "tp": case_tp, "fp": case_fp, "fn": case_fn,
                     "passed": case_fp == 0 and case_fn == 0})

    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {"cases": len(BENCHMARK), "true_positives": tp, "false_positives": fp,
            "false_negatives": fn, "precision": precision, "recall": recall,
            "f1": _f1(precision, recall), "case_accuracy": sum(r["passed"] for r in rows) / len(rows),
            "results": rows}
