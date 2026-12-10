import json
import matplotlib.pyplot as plt


def generate_charts(json_path: str = "outputs/results.json", output_dir: str = "outputs") -> None:
    """
    1. Load data from `json_path` using `json.load(...)`.
    2. Extract lists for each axis:
       - `iterations`: ["v0", "v1", "v2", "v3", "v4"]
       - `pylint_scores`: list of scores out of 10
       - `complexities`: list of max cyclomatic complexity values
       - `maintainability`: list of maintainability index values (/100)
       - `num_classes` and `num_interfaces`: evolution of OOP structure
    3. Create and save at least 2 clean charts (with title, legend, grid, and axis labels):
       - Chart 1 (`{output_dir}/quality_evolution.png`):
         Pylint score (/10) progression across iterations.
       - Chart 2 (`{output_dir}/architecture_evolution.png`):
         Drop in cyclomatic complexity vs. growth in number of classes/interfaces.
    4. Close figures (`plt.close()`) after each save (`plt.savefig(..., dpi=300)`).
    """
    with open(json_path, "r", encoding="utf-8") as f:
        results = json.load(f)

    iterations = []
    pylint_scores = []
    complexities = []
    maintainability = []
    num_classes = []
    num_interfaces = []

    for result in results:
        iterations.append("v" + str(result["iteration"]))
        pylint_scores.append(result["pylint_score"])
        complexities.append(result["max_complexity"])
        maintainability.append(result["maintainability_index"])
        num_classes.append(result["num_classes"])
        num_interfaces.append(result["num_interfaces"])

    plt.figure()
    plt.plot(iterations, pylint_scores, marker="o", label="Pylint score")
    plt.title("Pylint score evolution")
    plt.xlabel("Iteration")
    plt.ylabel("Score (/10)")
    plt.ylim(0, 10)
    plt.grid(True)
    plt.legend()
    plt.savefig(f"{output_dir}/quality_evolution.png", dpi=300)
    plt.close()

    plt.figure()
    plt.plot(iterations, complexities, marker="o", label="Max cyclomatic complexity")
    plt.plot(iterations, num_classes, marker="s", label="Number of classes")
    plt.plot(iterations, num_interfaces, marker="^", label="Number of interfaces (ABC)")
    plt.title("Architecture evolution")
    plt.xlabel("Iteration")
    plt.ylabel("Value")
    plt.grid(True)
    plt.legend()
    plt.savefig(f"{output_dir}/architecture_evolution.png", dpi=300)
    plt.close()