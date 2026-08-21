import json
import os
from typing import Any

import httpx
from dotenv import load_dotenv

from app.ai.prompt import SYSTEM_PROMPT
from app.schemas.schemas import StructuredQuery


load_dotenv()


class LLMService:
    """
    Local Ollama LLM service.

    The LLM only interprets the user's question.
    It NEVER accesses the database and NEVER generates SQL.
    """

    def __init__(self):
        self.base_url = os.getenv(
            "OLLAMA_BASE_URL",
            "http://localhost:11434",
        ).rstrip("/")

        self.model = os.getenv(
            "OLLAMA_MODEL",
            "llama3.2:latest",
        )

        self.timeout = float(
            os.getenv(
                "OLLAMA_TIMEOUT",
                "60",
            )
        )

    # ========================================================
    # CONFIGURATION
    # ========================================================

    def is_configured(self) -> bool:
        """
        Ollama does not require an API key.
        We consider the service configured when
        the local Ollama endpoint is available.
        """

        try:
            response = httpx.get(
                f"{self.base_url}/api/tags",
                timeout=5,
            )

            return response.status_code == 200

        except Exception:
            return False

    # ========================================================
    # PARSE QUESTION
    # ========================================================

    def parse_question(
        self,
        question: str,
    ) -> StructuredQuery:
        """
        Convert a natural-language question into
        a StructuredQuery using Ollama.
        """

        payload = {
            "model": self.model,
            "system": SYSTEM_PROMPT,
            "prompt": question,
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0,
            },
        }

        try:

            response = httpx.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout,
            )

            response.raise_for_status()

        except httpx.ConnectError as exc:

            raise RuntimeError(
                "Could not connect to Ollama. "
                "Make sure Ollama is running."
            ) from exc

        except httpx.TimeoutException as exc:

            raise RuntimeError(
                "Ollama request timed out."
            ) from exc

        except httpx.HTTPStatusError as exc:

            raise RuntimeError(
                f"Ollama returned HTTP "
                f"{exc.response.status_code}."
            ) from exc

        data = response.json()

        content = self._extract_content(
            data
        )

        parsed = self._parse_json(
            content
        )

        return StructuredQuery.model_validate(
            parsed
        )

    # ========================================================
    # EXTRACT RESPONSE
    # ========================================================

    def _extract_content(
        self,
        response: dict[str, Any],
    ) -> str:
        """
        Extract generated text from Ollama response.
        """

        content = response.get(
            "response"
        )

        if not content:
            raise ValueError(
                "Ollama returned an empty response."
            )

        return content

    # ========================================================
    # PARSE JSON
    # ========================================================

    def _parse_json(
        self,
        content: str,
    ) -> dict[str, Any]:
        """
        Convert Ollama's response into a JSON object.
        """

        content = content.strip()

        # Remove Markdown code fences if the model
        # accidentally adds them.

        if content.startswith("```"):

            lines = content.splitlines()

            if lines:
                lines = lines[1:]

            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]

            content = "\n".join(lines).strip()

        try:

            result = json.loads(
                content
            )

        except json.JSONDecodeError as exc:

            raise ValueError(
                "Ollama did not return valid JSON.\n"
                f"Response:\n{content}"
            ) from exc

        if not isinstance(
            result,
            dict,
        ):

            raise ValueError(
                "Ollama response must be a JSON object."
            )

        return result