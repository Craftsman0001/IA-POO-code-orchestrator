import os
import re
from abc import ABC, abstractmethod
from dotenv import load_dotenv
from groq import Groq

load_dotenv()


class AIProvider(ABC):
    # Common interface for any AI provider

    def generate_code(self, prompt: str) -> str:
        # Call the provider's API with the given prompt and return the cleaned code.
        raw_response = self._call_api(prompt)
        return self._clean_code(raw_response)

    def get_quota_status(self) -> dict:
        # Return the current quota status of the AI provider (e.g., remaining tokens, requests, etc.)
        return {}

    @abstractmethod
    def _call_api(self, prompt: str) -> str:
        # Each subclass implements its own API call
        pass

    def _clean_code(self, text: str) -> str:
        # Extract code from Markdown-style code blocks (```python ... ```) if present.
        match = re.search(r"```(?:python)?\s*\n(.*?)```", text, re.DOTALL)
        if match:
            return match.group(1).strip()
        return text.strip()


class GroqClient(AIProvider):
    # Concrete implementation using Groq's cloud API

    def __init__(self, model: str = "openai/gpt-oss-120b"):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError(
                "Missing API key: please set GROQ_API_KEY in your .env file."
            )
        self.client = Groq(api_key=api_key)
        self.model = model

    def get_quota_status(self) -> dict:
        # Return the current quota status of the Groq API (e.g., remaining tokens, requests, etc.)
        return self._quota_info.copy()

    def _call_api(self, prompt: str) -> str:
        # Use Groq's chat completion API to generate code based on the prompt.
        raw_response = self.client.chat.completions.with_raw_response.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a senior software architect specializing in Python and "
                        "Object-Oriented Programming. Respond ONLY with valid, executable "
                        "Python code. Do not include explanations."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            temperature=0.2,
        )
        headers = raw_response.headers
        completion = raw_response.parse()

        self._quota_info = {
            "used_tokens": completion.usage.total_tokens if completion.usage else 0,
            "remaining_tokens_min": headers.get("x-ratelimit-remaining-tokens", "N/A"),
            "remaining_requests_day": headers.get("x-ratelimit-remaining-requests", "N/A"),
        }

        return completion.choices[0].message.content or ""


def build_refactoring_prompt(current_code: str, report: dict) -> str:
    # Build a prompt for the AI to refactor the current code based on the analysis report.
    issues = report.get("detected_issues", [])
    if issues:
        formatted_issues = "\n".join(f"- {issue}" for issue in issues)
    else:
        formatted_issues = (
            "- Further decouple responsibilities and strengthen SOLID adherence."
        )

    return f"""Refactor the following Python code to significantly improve its Object-Oriented architecture.
                CURRENT EVALUATION METRICS:
                - Pylint score: {report.get("pylint_score", 0)}/10
                - Max cyclomatic complexity: {report.get("max_complexity", 0)}
                - Number of classes: {report.get("num_classes", 0)}
                - Number of abstract interfaces (ABC): {report.get("num_interfaces", 0)}

                DETECTED ISSUES TO FIX:
                {formatted_issues}

                MANDATORY REFACTORING RULES:
                1. Fix all detected architectural flaws and code smells listed above.
                2. Apply SOLID principles (Single Responsibility, Open/Closed, Dependency Inversion).
                3. Eliminate long if/elif/else chains by introducing abstract interfaces (`from abc import ABC, abstractmethod`) and design patterns such as Strategy or Factory.
                4. CRITICAL CONSTRAINT: Keep the exact entry-point class name `OrderManager` and the exact public method signatures `calculate_total` and `process_payment` unchanged so existing Pytest unit tests do not break.
                5. Add clean docstrings and follow PEP 8 naming conventions to maximize the Pylint score.
                6. Output ONLY valid, executable Python code (no prose, no explanations).

                CURRENT CODE TO REFACTOR:
                ```python
                {current_code}
                ```"""