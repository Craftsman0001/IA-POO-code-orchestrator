import os
import json
import time
from llm_client import GroqClient, build_refactoring_prompt
from analyzer import analyze_code
from visualizer import generate_charts


def main():
    # Orchestrator for the AI-driven code refactoring process.
    # Ensure the outputs directory exists
    os.makedirs("outputs", exist_ok=True)

    ai = GroqClient(model="openai/gpt-oss-120b")

    with open("case_study/prompt_init.txt", "r", encoding="utf-8") as f:
        initial_prompt = f.read()

    results_history = []
    num_iterations = 5
    current_code = ""
    latest_report = {}

    for i in range(num_iterations):
        if i == 0:
            prompt = initial_prompt
        else:
            prompt = build_refactoring_prompt(current_code, latest_report)

        generated = ai.generate_code(prompt)
        quota = ai.get_quota_status()

        with open(f"outputs/code_v{i}.py", "w", encoding="utf-8") as f:
            f.write(generated)

        latest_report = analyze_code(f"outputs/code_v{i}.py")
        if latest_report["tests_passed"]:
            current_code = generated

        latest_report = analyze_code(f"outputs/code_v{i}.py")
        latest_report["iteration"] = i
        results_history.append(latest_report)

        if latest_report["tests_passed"]:
            tests = "PASS"
        else:
            tests = "FAIL"
        print(
            f"Iteration {i} | Pylint: {latest_report['pylint_score']}/10 | "
            f"Complexity: {latest_report['max_complexity']} | "
            f"MI: {latest_report['maintainability_index']}/100 | Tests: {tests} | "
            f"Tokens used: {quota['used_tokens']} (Remaining/min: {quota['remaining_tokens_min']})"
        )
        if i < num_iterations - 1:
            time.sleep(60)

    with open("outputs/results.json", "w", encoding="utf-8") as f:
        json.dump(results_history, f, indent=4)

    generate_charts("outputs/results.json")


if __name__ == "__main__":
    main()