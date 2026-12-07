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
    pass