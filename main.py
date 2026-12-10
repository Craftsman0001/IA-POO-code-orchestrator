import os
import json
from llm_client import GroqClient, build_refactoring_prompt
from analyzer import analyze_code
from visualizer import generate_charts


def main():
    """
    1. Create the `outputs/` folder if it does not exist (`os.makedirs("outputs", exist_ok=True)`).
    2. Instantiate the AI client: `ai = GroqClient(model="llama-3.3-70b-versatile")`.
    3. Read the initial specification from `cas_etude/prompt_init.txt`.
    4. Initialize `results_history = []` and `num_iterations = 5`.
    5. Loop from `i = 0` to `num_iterations - 1`:
       - If `i == 0`: `prompt = initial_prompt`
       - Else: `prompt = build_refactoring_prompt(current_code, latest_report)`
       - Generate code: `current_code = ai.generate_code(prompt)`
       - Save generated code to `outputs/code_v{i}.py`
       - Evaluate the code: `latest_report = analyze_code(f"outputs/code_v{i}.py")`
       - Add `"iteration": i` to `latest_report` and append it to `results_history`
       - Print a clean progress summary in the terminal (Iteration, Pylint score, Complexity, Tests PASS/FAIL)
    6. Save `results_history` to `outputs/results.json` (`json.dump(..., indent=4)`).
    7. Call `generate_charts("outputs/results.json")`.
    """
    os.makedirs("outputs", exist_ok=True)

    ai = GroqClient(model="llama-3.3-70b-versatile")

    with open("cas_etude/prompt_init.txt", "r", encoding="utf-8") as f:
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

        current_code = ai.generate_code(prompt)

        with open(f"outputs/code_v{i}.py", "w", encoding="utf-8") as f:
            f.write(current_code)

        latest_report = analyze_code(f"outputs/code_v{i}.py")
        latest_report["iteration"] = i
        results_history.append(latest_report)

        if latest_report["tests_passed"]:
            tests = "PASS"
        else:
            tests = "FAIL"
        print(f"Iteration {i} | Pylint: {latest_report['pylint_score']}/10 | "
              f"Complexity: {latest_report['max_complexity']} | Tests: {tests}")

    with open("outputs/results.json", "w", encoding="utf-8") as f:
        json.dump(results_history, f, indent=4)

    generate_charts("outputs/results.json")


if __name__ == "__main__":
    main()