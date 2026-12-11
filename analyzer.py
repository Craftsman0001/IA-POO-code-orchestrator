import ast
import time
import subprocess
import os
from radon.complexity import cc_visit
from radon.metrics import mi_visit


def analyze_code(code_path: str, tests_path: str = "case_study/test_suite.py") -> dict:
    """
    Single entry point called by main.py.
    Must ALWAYS return a dictionary with the exact keys defined below.
    """
    detected_issues = []

    # 1. DYNAMIC ANALYSIS (Pytest + execution time)
    # - Pass `code_path` to pytest via `env = os.environ.copy(); env["CODE_TO_TEST"] = code_path`
    # - Measure execution time using `time.perf_counter()` before and after `subprocess.run(["pytest", tests_path], env=env, ...)`
    # - Set `tests_passed = True` if `returncode == 0` (otherwise `False` and append error details to `detected_issues`)
    tests_passed = False
    execution_time_ms = 0.0

    # 2. STATIC ANALYSIS — PYLINT (Score out of 10 + OOP code smells)
    # - Run `pylint code_path` via `subprocess.run(..., capture_output=True, text=True)`
    # - Extract the score out of 10 (e.g., "Your code has been rated at 6.50/10") using regex
    # - Extract key warning/convention messages and append them to `detected_issues`
    pylint_score = 0.0

    # 3. STATIC ANALYSIS — RADON (Cyclomatic complexity + Maintainability Index)
    # - Read the text content of `code_path`
    # - Use `cc_visit(code)` to find the maximum cyclomatic complexity (`max_complexity`)
    # - Use `mi_visit(code, multi=True)` to compute the maintainability index (/100)
    # - If `max_complexity > 5`, append a message to `detected_issues` (e.g., "High cyclomatic complexity; refactor using Strategy pattern")
    max_complexity = 0
    maintainability_index = 0.0

    # 4. STATIC ANALYSIS — NATIVE AST (Number of classes and ABC interfaces)
    # - Parse the code with `tree = ast.parse(code)`
    # - Count `ast.ClassDef` nodes -> `num_classes`
    # - Check how many classes inherit from `ABC` -> `num_interfaces`
    # - If `num_classes <= 1` or `num_interfaces == 0`, append a recommendation to `detected_issues`
    num_classes = 0
    num_interfaces = 0

    return {
        "tests_passed": tests_passed,
        "execution_time_ms": round(execution_time_ms, 2),
        "pylint_score": pylint_score,
        "max_complexity": max_complexity,
        "maintainability_index": round(maintainability_index, 2),
        "num_classes": num_classes,
        "num_interfaces": num_interfaces,
        "detected_issues": detected_issues,
    }