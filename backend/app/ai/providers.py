from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Protocol


# An external AI request or response could not be processed.
class AIProviderError(RuntimeError):
    """An external AI request or response could not be processed."""


# Defines the text-completion interface shared by remediation providers.
class AIProvider(Protocol):
    # Define the adapter contract: accept system and user prompts and return generated text.
    def complete(self, system_prompt: str, user_prompt: str) -> str: ...


# Send the JSON payload with a timeout and decode the response, translating request failures
# into provider errors.
def _post_json(url: str, headers: dict[str, str], payload: dict, timeout: int) -> dict:
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = response.read(1_000_001)
        if len(data) > 1_000_000:
            raise AIProviderError("AI response exceeded size limit")
        parsed = json.loads(data)
        if not isinstance(parsed, dict):
            raise AIProviderError("Unexpected AI response structure")
        return parsed
    except urllib.error.HTTPError as exc:
        raise AIProviderError(f"AI provider returned HTTP {exc.code}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise AIProviderError(
            "AI provider network request failed or timed out"
        ) from exc
    except (UnicodeError, ValueError) as exc:
        raise AIProviderError("AI provider returned invalid JSON") from exc


# Calls the OpenAI Responses API.
class OpenAIProvider:
    """Calls the OpenAI Responses API."""

    # Store the credentials, model, and timeout for subsequent completion requests.
    def __init__(self, *, api_key: str, model: str, timeout: int = 30):
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    # Submit both prompts and extract the generated text from the provider response.
    def complete(self, system_prompt: str, user_prompt: str) -> str:
        response = _post_json(
            "https://api.openai.com/v1/responses",
            {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            {
                "model": self.model,
                "instructions": system_prompt,
                "input": user_prompt,
                "max_output_tokens": 3500,
                "text": {"format": {"type": "json_object"}},
            },
            self.timeout,
        )
        texts = [
            item["text"]
            for output in response.get("output", [])
            if isinstance(output, dict)
            for item in output.get("content", [])
            if isinstance(item, dict)
            and item.get("type") == "output_text"
            and isinstance(item.get("text"), str)
        ]
        if not texts:
            raise AIProviderError("OpenAI response contained no output text")
        return "".join(texts)


# Calls the Anthropic Messages API.
class AnthropicProvider:
    """Calls the Anthropic Messages API."""

    # Store the credentials, model, and timeout for subsequent completion requests.
    def __init__(self, *, api_key: str, model: str, timeout: int = 30):
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    # Submit both prompts and extract the generated text from the provider response.
    def complete(self, system_prompt: str, user_prompt: str) -> str:
        response = _post_json(
            "https://api.anthropic.com/v1/messages",
            {
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json",
            },
            {
                "model": self.model,
                "system": system_prompt,
                "max_tokens": 3500,
                "messages": [{"role": "user", "content": user_prompt}],
            },
            self.timeout,
        )
        texts = [
            item["text"]
            for item in response.get("content", [])
            if isinstance(item, dict)
            and item.get("type") == "text"
            and isinstance(item.get("text"), str)
        ]
        if not texts:
            raise AIProviderError("Anthropic response contained no text content")
        return "".join(texts)
