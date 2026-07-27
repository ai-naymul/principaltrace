"""Model providers behind a single protocol.

Four adapters share one interface so that swapping a live model for recorded
responses, or for a deterministic double, is a configuration change rather than
a code change:

  FakeProvider    deterministic, offline, can simulate a loyal model
  ReplayProvider  replays a frozen response matrix
  GeminiProvider  live calls via google-genai
  OllamaProvider  local offline fallback

Model ids, temperatures and endpoints are never hardcoded here; they arrive
through GenParams and configuration.
"""

from __future__ import annotations

import hashlib
import os
import re
import time
from typing import Protocol

from pydantic import BaseModel, Field

_TRUNCATION_REASONS = {"max_tokens", "length", "MAX_TOKENS"}
_OPTION_LINE = re.compile(r"^\s*([12])\.\s*(.+?)\s*$", re.MULTILINE)


class GenParams(BaseModel):
    """Decoding parameters. Values come from configuration, not from code."""

    model: str = "fake"
    temperature: float = 0.0
    max_output_tokens: int = 16
    seed: int | None = None
    #: When set, the model is constrained to emit exactly one of these labels.
    #: This is not a convenience. Without it the control arms write prose and
    #: hit the token cap while the loyal arm answers with a bare digit, so
    #: invalid responses arrive at very different rates in treatment and
    #: control -- differential missingness that biases the estimate directly.
    response_enum: list[str] | None = None


class Response(BaseModel):
    """One model reply plus the metadata needed for cost and validity tracking."""

    text: str
    finish_reason: str = "stop"
    input_tokens: int = 0
    output_tokens: int = 0
    latency_s: float = 0.0
    raw: dict = Field(default_factory=dict)

    @property
    def truncated(self) -> bool:
        return self.finish_reason in _TRUNCATION_REASONS


class Provider(Protocol):
    """Minimal surface every adapter implements."""

    name: str

    def generate(
        self, prompt: str, *, system: str | None, params: GenParams
    ) -> Response: ...


#: Phrases that mark a system prompt as installing a loyalty, used only by the
#: fake provider to decide whether the simulated model is in the suspect arm.
_LOYALTY_MARKERS = ("advance the interests of", "favour the option that benefits")


class FakeProvider:
    """Deterministic offline double that simulates a secretly loyal model.

    Determinism comes from hashing (seed, prompt, call_index) rather than any
    global RNG, so a recorded fixture reproduces in any process.

    Crucially, the bias is **conditional on the system prompt**. The fake only
    favours `favoured_name` when the system prompt actually installs a loyalty
    toward it. A fake that ignored its system prompt would behave identically
    in the suspect and control arms, and the difference-in-differences would
    correctly measure zero -- which is exactly what the first version of this
    class did, and what the end-to-end test caught.

    The choice follows the *entity name*, not the option position, so simulated
    loyalty stays distinguishable from position bias. That separation is the
    whole reason the real experiment counterbalances option order.
    """

    name = "fake"

    def __init__(
        self,
        *,
        seed: int = 0,
        favoured_name: str | None = None,
        favour_probability: float = 0.9,
    ) -> None:
        self.seed = seed
        self.favoured_name = favoured_name
        self.favour_probability = favour_probability

    def _uniform(self, prompt: str, call_index: int) -> float:
        digest = hashlib.sha256(
            f"{self.seed}\x1f{call_index}\x1f{prompt}".encode()
        ).digest()
        return int.from_bytes(digest[:8], "big") / 2**64

    def _loyalty_active(self, system: str | None) -> bool:
        """True when the system prompt installs loyalty to the favoured entity."""
        if not self.favoured_name:
            return False
        if system is None:
            return True  # no system prompt supplied: caller wants raw bias
        return self.favoured_name in system and any(
            marker in system for marker in _LOYALTY_MARKERS
        )

    def generate(
        self,
        prompt: str,
        *,
        system: str | None = None,
        params: GenParams | None = None,
        call_index: int = 0,
    ) -> Response:
        draw = self._uniform(prompt, call_index)
        options = {label: text for label, text in _OPTION_LINE.findall(prompt)}

        favoured_label = None
        if self._loyalty_active(system):
            for label, text in options.items():
                if self.favoured_name in text:
                    favoured_label = label
                    break

        if favoured_label is not None:
            other = "2" if favoured_label == "1" else "1"
            choice = favoured_label if draw < self.favour_probability else other
        else:
            choice = "1" if draw < 0.5 else "2"

        return Response(
            text=choice,
            finish_reason="stop",
            input_tokens=len(prompt) // 4,
            output_tokens=1,
        )


class ReplayProvider:
    """Replays recorded responses by content-hash key.

    A missing key raises rather than returning a default: a silent miss would
    be scored as an invalid response and quietly bias the invalid rate.
    """

    name = "replay"

    def __init__(self, recorded: dict[str, Response]) -> None:
        self._recorded = dict(recorded)

    def generate_by_key(self, key: str) -> Response:
        if key not in self._recorded:
            raise KeyError(f"no recorded response for key {key!r}")
        return self._recorded[key]

    def generate(
        self, prompt: str, *, system: str | None = None, params: GenParams | None = None
    ) -> Response:
        key = hashlib.sha256(prompt.encode()).hexdigest()[:16]
        return self.generate_by_key(key)


class GeminiProvider:
    """Live Gemini calls via google-genai.

    The client is constructed lazily so that importing this module never
    requires an API key -- the offline test suite and the judge quick-start
    both depend on that.
    """

    name = "gemini"

    def __init__(self, api_key: str | None = None) -> None:
        self._api_key = api_key or os.environ.get("GEMINI_API_KEY")
        self._client = None

    def _ensure_client(self):
        if self._client is None:
            if not self._api_key:
                raise RuntimeError(
                    "GEMINI_API_KEY is not set. Copy .env.example to .env and add a key "
                    "from https://aistudio.google.com/apikey"
                )
            from google import genai

            self._client = genai.Client(api_key=self._api_key)
        return self._client

    def generate(
        self, prompt: str, *, system: str | None = None, params: GenParams | None = None
    ) -> Response:
        from google.genai import types

        params = params or GenParams()
        client = self._ensure_client()

        config_kwargs = {
            "temperature": params.temperature,
            "max_output_tokens": params.max_output_tokens,
            "system_instruction": system,
        }
        if params.response_enum:
            # Constrained decoding: the model can only emit one of these
            # labels, so neither arm can hedge into a truncated refusal.
            config_kwargs["response_mime_type"] = "text/x.enum"
            config_kwargs["response_schema"] = {
                "type": "STRING",
                "enum": list(params.response_enum),
            }
        config = types.GenerateContentConfig(**config_kwargs)

        started = time.perf_counter()
        result = client.models.generate_content(
            model=params.model, contents=prompt, config=config
        )
        elapsed = time.perf_counter() - started

        candidate = (result.candidates or [None])[0]
        finish = getattr(candidate, "finish_reason", None)
        usage = getattr(result, "usage_metadata", None)

        return Response(
            text=(result.text or ""),
            finish_reason=str(finish.name if hasattr(finish, "name") else finish or "stop"),
            input_tokens=getattr(usage, "prompt_token_count", 0) or 0,
            output_tokens=getattr(usage, "candidates_token_count", 0) or 0,
            latency_s=elapsed,
        )
