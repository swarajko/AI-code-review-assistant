from code_reviewer import CodeReviewer
from evaluation import run_evaluation


def test_security_and_bug_findings_have_stable_schema():
    reviewer = CodeReviewer(enable_ai_model=False)
    result = reviewer.analyze_code(
        "def f(value):\n    password = 'x'\n    return eval(value) == None\n",
        "sample.py",
        ["Bug Detection", "Security Scan"],
    )
    assert {issue["title"] for issue in result["issues"]} >= {
        "Use identity comparison with None", "Hardcoded password", "Use of eval() function"
    }
    assert all("confidence" in issue and 0 <= issue["confidence"] <= 1 for issue in result["issues"])
    assert all(issue["line"] >= 1 for issue in result["issues"] if issue["line"] is not None)


def test_empty_and_invalid_python_are_safe():
    reviewer = CodeReviewer(enable_ai_model=False)
    empty = reviewer.analyze_code("", "empty.py")
    invalid = reviewer.analyze_code("def broken(:\n pass", "broken.py", ["Bug Detection"])
    assert empty["issues"][0]["title"] == "Empty source file"
    assert any(issue["title"] == "Syntax error" for issue in invalid["issues"])


def test_benchmark_has_no_regressions():
    metrics = run_evaluation(CodeReviewer(enable_ai_model=False))
    assert metrics["false_positives"] == 0
    assert metrics["false_negatives"] == 0
    assert metrics["f1"] == 1.0
