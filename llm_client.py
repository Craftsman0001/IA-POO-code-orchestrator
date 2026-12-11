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
        cleaned = text.strip()
        match = re.search(r"```(?:python)?\s*\n(.*?)```", cleaned, re.DOTALL)
        if match:
            cleaned = match.group(1).strip()
        else:
            cleaned = re.sub(r"^```(?:python)?\s*\n?", "", cleaned)
            cleaned = re.sub(r"\n?```$", "", cleaned).strip()
        return cleaned + "\n"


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
            reasoning_effort="low",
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
        limited_issues = issues[:30]
        formatted_issues = "\n".join(f"- {issue}" for issue in limited_issues)
        if len(formatted_issues) > 6000:
            formatted_issues = (
                formatted_issues[:6000] + "\n... [truncated to fit token limit]"
            )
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
                1. Fix all detected test failures, architectural flaws, and code smells listed above.
                2. Apply SOLID principles using `from abc import ABC, abstractmethod` (Strategy and Factory patterns). Do NOT use `@dataclass` or `typing.Protocol`.
                3. Add `# pylint: disable=too-few-public-methods` directly above EVERY abstract `ABC` interface AND every concrete Strategy/Factory class (e.g., `# pylint: disable=too-few-public-methods\nclass DiscountStrategy(ABC):`), because all of them intentionally expose a single public method.
                4. CRITICAL CONTRACT CONSTRAINT: Keep the exact entry-point class `OrderManager` and these exact public method signatures and defaults unchanged (add `# pylint: disable=too-many-arguments,too-many-positional-arguments` on them):
                   - `calculate_total(self, gross_amount: float, customer_type: str, shipping_mode: str, promo_code: str = "", region: str = "QC") -> float`
                   - `process_payment(self, gross_amount: float, customer_type: str, shipping_mode: str, payment_method: str, promo_code: str = "", region: str = "QC") -> str`
                   - `get_order_history(self) -> list[dict]`
                5. Preserve all business rules:
                   - Customer discounts on `gross_amount`: standard 0%, premium 10% (15% if >=200), enterprise 15% (20% if >=500).
                   - Promo codes on discounted subtotal: `""` ($0), `WELCOME10` (-$10 if subtotal >=50 else ValueError), `SAVE20` (-20%, max $50).
                   - Taxes on post-promo subtotal: QC 14.975%, ON 13%, US 7%, EU 20%.
                   - Shipping based on `gross_amount`: standard ($5 if <50 else $0), express ($15 if <150 else $8), pickup_point ($0 for enterprise else $3).
                   - Payment fee on order total: card (+2.5%), paypal (+3% + $0.30), bank_transfer ($0 if total >=100 else ValueError).
                   - Exact return string: `"Payment of $<final_amount:.2f> confirmed via <payment_method> (Region: <region>)"` and history dict keys `customer_type`, `region`, `payment_method`, `final_amount`.
                6. Add concise ONE-LINE docstrings ('''Short summary.''') to every module, class, and method (avoid multi-line docstrings to keep the file compact under 300 lines), ensure a trailing newline, and remove unused imports.
                7. Output ONLY valid, executable Python code (no prose, no explanations).

                CURRENT CODE TO REFACTOR:
                ```python
                {current_code}
                ```"""