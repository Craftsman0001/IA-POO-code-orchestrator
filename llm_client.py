import os
import re
from abc import ABC, abstractmethod
from dotenv import load_dotenv
from groq import Groq

load_dotenv()


class AIProvider(ABC):
    # Common interface for any AI provider

    def generate_code(self, prompt: str) -> str:
        """
        Main method called by main.py.
        Sends the prompt to the AI and returns clean, executable Python code.
        """
        raw_response = self._call_api(prompt)
        return self._clean_code(raw_response)

    @abstractmethod
    def _call_api(self, prompt: str) -> str:
        # Each subclass implements its own API call
        pass

    def _clean_code(self, text: str) -> str:
        """
        - Use the `re` module to extract only the Python code located
          between ```python and ``` markdown fences.
        - If no markdown fences are present, return `text.strip()`.
        """
        pass


class GroqClient(AIProvider):
    # Concrete implementation using Groq's free API (Llama 3)

    def __init__(self, model: str = "llama-3.3-70b-versatile"):
        """
        - Retrieve the API key via `os.getenv("GROQ_API_KEY")` (or `os.getenv("API_KEY")`).
        - Initialize `self.client = Groq(api_key=...)` and `self.model = model`.
        """
        pass

    def _call_api(self, prompt: str) -> str:
        """
        - Call `self.client.chat.completions.create(...)` using `self.model`.
        - Include a system message: "You are an expert in Python and OOP.
          Respond only with valid, executable Python code."
        - Return the response text (`completion.choices[0].message.content`).
        """
        pass


def build_refactoring_prompt(current_code: str, report: dict) -> str:
    """
    - Take `current_code` and the `report` dictionary produced by analyzer.py.
    - Build and return a clear prompt instructing the AI to refactor this code:
      1. Fix the architectural flaws listed in `report["detected_issues"]`.
      2. Apply SOLID principles, reduce cyclomatic complexity (eliminate
         large if/elif blocks), and introduce interfaces (ABC) or design patterns.
      3. MANDATORY: Keep the exact entry-point class name (`OrderManager`) and
         method signatures (`calculate_total` and `process_payment`) unchanged
         so Pytest tests do not break.
      4. Respond only with executable Python code.
    """
    pass