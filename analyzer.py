import ast
import os
import re
import subprocess
import sys
import time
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
    # - Measure execution time using `time.perf_counter()` before and after the pytest subprocess.
    # - Set `tests_passed` from the return code and append error details on failure.
    tests_passed = False
    execution_time_ms = 0.0

    env = os.environ.copy()
    env["CODE_TO_TEST"] = code_path
    start_time = time.perf_counter()
    try:
        test_result = subprocess.run(
            [sys.executable, "-m", "pytest", tests_path, "-x", "--tb=short", "-q"],
            env=env,
            capture_output=True,
            text=True,
        )
        tests_passed = test_result.returncode == 0
        if not tests_passed:
            details = "\n".join(
                part for part in (test_result.stdout, test_result.stderr) if part
            )
            if len(details) > 1500:
                details = details[:1500] + "\n... [pytest output truncated]"
            detected_issues.append(
                "Pytest failed:\n" + details
                if details
                else f"Pytest exited with status {test_result.returncode}."
            )
    except OSError as error:
        detected_issues.append(f"Pytest could not be run: {error}")
    finally:
        execution_time_ms = (time.perf_counter() - start_time) * 1000

    # 2. STATIC ANALYSIS — PYLINT (Score out of 10 + OOP code smells)
    # - Run Pylint on `code_path` and capture its output.
    # - Extract the score out of 10 using regex.
    # - Extract key warning/convention messages and append them to `detected_issues`.
    pylint_score = 0.0
    try:
        pylint_result = subprocess.run(
            [sys.executable, "-m", "pylint", code_path],
            capture_output=True,
            text=True,
        )
        pylint_output = "\n".join(
            part for part in (pylint_result.stdout, pylint_result.stderr) if part
        )
        score_match = re.search(
            r"rated at ([0-9]+(?:\.[0-9]+)?)/10", pylint_output
        )
        if score_match:
            pylint_score = float(score_match.group(1))

        for line in pylint_output.splitlines():
            message_match = re.search(r"\b([A-Z]\d{4}):", line)
            if message_match and message_match.group(1)[0] in {
                "F",
                "E",
                "W",
                "C",
                "R",
            }:
                detected_issues.append(f"Pylint: {line.strip()}")
        if not score_match:
            detected_issues.append(
                "Pylint score could not be extracted:\n" + pylint_output
            )
    except OSError as error:
        detected_issues.append(f"Pylint could not be run: {error}")

    # 3. STATIC ANALYSIS — RADON (Cyclomatic complexity + Maintainability Index)
    # - Read the text content of `code_path`.
    # - Use `cc_visit(code)` for maximum cyclomatic complexity and
    #   `mi_visit(code, multi=True)` for maintainability index (/100).
    max_complexity = 0
    maintainability_index = 0.0
    try:
        with open(code_path, "r", encoding="utf-8") as source_file:
            code = source_file.read()
    except OSError as error:
        code = ""
        detected_issues.append(f"Could not read code file: {error}")

    # 4. STATIC ANALYSIS — NATIVE AST (Number of classes and ABC interfaces)
    # - Parse the code with `ast.parse(code)` and count `ast.ClassDef` nodes.
    # - Count classes inheriting from `ABC`.
    # - Recommend improvements when there is at most one class or no ABC interface.
    num_classes = 0
    num_interfaces = 0
    try:
        tree = ast.parse(code)
        classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        num_classes = len(classes)
        num_interfaces = sum(
            1
            for class_node in classes
            if any(
                (isinstance(base, ast.Name) and base.id == "ABC")
                or (isinstance(base, ast.Attribute) and base.attr == "ABC")
                for base in class_node.bases
            )
        )

        if code.strip():
            complexities = cc_visit(code)
            if complexities:
                max_complexity = max(block.complexity for block in complexities)
            maintainability_index = mi_visit(code, multi=True)
    except SyntaxError as error:
        detected_issues.append(f"Python syntax error: {error}")

    if max_complexity > 5:
        detected_issues.append(
            "High cyclomatic complexity; consider simplifying the code."
        )
    if num_classes <= 1:
        detected_issues.append(
            "The code has one or fewer classes; consider separating its responsibilities."
        )
    if num_interfaces == 0:
        detected_issues.append(
            "No ABC interface was found; consider defining an abstract interface."
        )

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