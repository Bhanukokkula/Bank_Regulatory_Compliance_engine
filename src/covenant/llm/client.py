"""Single chokepoint for every LLM call in the project.

Hard constraints enforced here, in exactly one place:
  1. Model is pinned to Gemini Flash, temperature=0.
  2. Every (prompt, system, model, temperature) tuple is cached to disk by hash,
     so re-running the pipeline never re-calls the model for the same input.
  3. On quota / rate-limit / 429, raise QuotaExceededError immediately. No retry,
     no fallback model, no fabricated output. The caller is expected to let this
     propagate and stop the run.
"""

import hashlib
import json
from pathlib import Path

from covenant.config import (
    GEMINI_API_KEY_ENV_VARS,
    GEMINI_MODEL,
    GEMINI_TEMPERATURE,
    LLM_CACHE_DIR,
    get_gemini_api_key,
)

QUOTA_MARKERS = (
    "429",
    "RESOURCE_EXHAUSTED",
    "rate limit",
    "rate_limit",
    "quota",
)


class QuotaExceededError(RuntimeError):
    """Raised when the LLM provider reports a quota / rate-limit error.

    Callers must let this propagate. Do not catch-and-retry, do not catch-and-
    fall back to another model. The run stops here and reports.
    """

    def __init__(self, message: str, *, where: str, raw_error: Exception | None = None):
        super().__init__(message)
        self.where = where
        self.raw_error = raw_error


class MissingAPIKeyError(RuntimeError):
    pass


def _prompt_hash(
    *,
    model: str,
    temperature: float,
    system: str | None,
    prompt: str,
    schema_name: str | None = None,
) -> str:
    payload = json.dumps(
        {
            "model": model,
            "temperature": temperature,
            "system": system,
            "prompt": prompt,
            "schema_name": schema_name,
        },
        sort_keys=True,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class LLMClient:
    """Thin wrapper around Gemini Flash with disk caching and quota stop-and-report.

    model/temperature are fixed at construction and are not meant to be overridden
    by callers (constraint #1: provider/model is pinned project-wide).
    """

    def __init__(
        self,
        *,
        model: str = GEMINI_MODEL,
        temperature: float = GEMINI_TEMPERATURE,
        cache_dir: Path = LLM_CACHE_DIR,
    ):
        self.model = model
        self.temperature = temperature
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._client = None  # lazily constructed; tests never need a real client

    def _cache_path(self, key: str) -> Path:
        return self.cache_dir / f"{key}.json"

    def _read_cache(self, key: str) -> str | None:
        path = self._cache_path(key)
        if path.exists():
            return json.loads(path.read_text())["response"]
        return None

    def _write_cache(self, key: str, prompt: str, system: str | None, response: str) -> None:
        path = self._cache_path(key)
        path.write_text(
            json.dumps(
                {
                    "model": self.model,
                    "temperature": self.temperature,
                    "system": system,
                    "prompt": prompt,
                    "response": response,
                },
                indent=2,
            )
        )

    def _get_client(self):
        if self._client is None:
            api_key = get_gemini_api_key()
            if not api_key:
                raise MissingAPIKeyError(
                    "No Gemini API key found. Set one of: " + ", ".join(GEMINI_API_KEY_ENV_VARS)
                )
            from google import genai  # imported lazily so tests don't need the package live

            self._client = genai.Client(api_key=api_key)
        return self._client

    def generate(
        self,
        prompt: str,
        *,
        system: str | None = None,
        response_schema: type | None = None,
    ) -> str:
        """Return the raw text response for `prompt`, using the disk cache when possible.

        If `response_schema` is given (a Pydantic model, or `list[SomeModel]`), the
        model is asked for structured JSON conforming to that schema and the raw
        JSON text is returned (still cached, still text - callers parse it).
        """
        schema_name = (
            getattr(response_schema, "__name__", str(response_schema))
            if (response_schema is not None)
            else None
        )
        key = _prompt_hash(
            model=self.model,
            temperature=self.temperature,
            system=system,
            prompt=prompt,
            schema_name=schema_name,
        )
        cached = self._read_cache(key)
        if cached is not None:
            return cached

        client = self._get_client()
        try:
            from google.genai import types

            config_kwargs = dict(
                temperature=self.temperature,
                system_instruction=system,
            )
            if response_schema is not None:
                config_kwargs["response_mime_type"] = "application/json"
                config_kwargs["response_schema"] = response_schema
            config = types.GenerateContentConfig(**config_kwargs)
            result = client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=config,
            )
            text = result.text or ""
        except Exception as exc:  # noqa: BLE001 - we deliberately inspect any exception
            if self._is_quota_error(exc):
                raise QuotaExceededError(
                    f"Gemini quota/rate-limit error during generate(): {exc}",
                    where="LLMClient.generate",
                    raw_error=exc,
                ) from exc
            raise

        self._write_cache(key, prompt, system, text)
        return text

    @staticmethod
    def _is_quota_error(exc: Exception) -> bool:
        text = f"{type(exc).__name__} {exc}"
        code = getattr(exc, "code", None)
        if code in (429, "429", "RESOURCE_EXHAUSTED"):
            return True
        return any(marker.lower() in text.lower() for marker in QUOTA_MARKERS)
