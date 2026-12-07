# 8INF957 — AI Code Generation Orchestrator Guided by OOP Principles

![Course](https://img.shields.io/badge/Course-8INF957_Advanced_OOP-1E3A8A?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Analysis](https://img.shields.io/badge/Analysis-Pylint_%7C_Radon-2EA44F?style=for-the-badge)
![Tests](https://img.shields.io/badge/Tests-Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)

Project carried out as part of the course **8INF957 — Advanced Object-Oriented Programming**

## Project Description

Large Language Models (LLMs) quickly generate functional code, but frequently neglect software architecture best practices: tight coupling, monolithic classes (*God Classes*), conditional cascades (`if/elif/else`), and violations of SOLID principles.

This project provides a Python orchestration tool that guides AI code generation through an automated feedback loop combining:
1. **Static analysis (`Pylint`, `Radon`, `AST`):** Evaluates the structural quality of the code at rest (overall score, cyclomatic complexity, maintainability index, number of classes, and use of interfaces).
2. **Dynamic analysis (`Pytest`, `time`):** Verifies by executing the generated code that it still complies with business rules and runs without errors after each refactoring.
3. **Guided iterative refactoring:** Automatically injects the detected architectural flaws into a new prompt to force the AI to restructure its code using design patterns and Inversion of Control (IoC).

## Prerequisites and Installation

### 1. Prerequisites
- Python 3.10+
- A API key (available at [console.groq.com](https://console.groq.com)).

### 2. Clone the repository
```bash
git clone https://github.com/Craftsman0001/IA-POO-code-orchestrator.git
```

### 3. Install required libraries
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Create a `.env` file at the root of the project and enter your API key:
```env
API_KEY=your_api_key_here
```

---

## Running the Project

Run the full pipeline from the project root:
```bash
python main.py
```

## Evaluated Metrics

| Tool | Analysis Type | Extracted Metrics |
| :--- | :--- | :--- |
| **Pylint** | Static | Overall score out of 10, detection of *Code Smells*, and convention violations |
| **Radon** | Static | Maximum cyclomatic complexity (McCabe) and maintainability index (/100) |
| **AST (native)** | Static | Number of classes, class sizes, and presence of abstract classes (`ABC`) |
| **Pytest** | Dynamic | Unit test pass rate (%) and execution time (ms) |

---

## Team

- Dylan MARTY

- Nicolas DEFOUR

- Tefiniaina RAJAONSON