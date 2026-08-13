from abc import ABC, abstractmethod

from google import genai
from google.genai import types

from utils.config import settings


class LLMProvider(ABC):
    """Generic interface for Large Language Model providers."""

    @abstractmethod
    def generate(self, prompt: str) -> str:
        """Generate a text response."""
        raise NotImplementedError

    @abstractmethod
    def generate_json(self, prompt: str, schema: dict) -> str:
        """Generate a structured JSON response."""
        raise NotImplementedError


class GeminiProvider(LLMProvider):
    """Gemini implementation of the LLM provider."""

    def __init__(self):
        self.client = genai.Client(
            api_key=settings.gemini_api_key
        )
        self.model = settings.gemini_model

    def generate(self, prompt: str) -> str:
        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
        )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        return response.text.strip()

    def generate_json(
        self,
        prompt: str,
        schema: dict,
    ) -> str:

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=schema,
            ),
        )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty JSON response."
            )

        return response.text.strip()