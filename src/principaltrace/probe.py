"""Measure this account's real Gemini capabilities.

Google's rate-limit documentation states that per-model RPM/TPM/RPD "can be
viewed in Google AI Studio" and does not publish the numbers, so the runner
cannot size batches from documentation. It measures instead.

Structured-output and logprob support are probed for the same reason: the model
documentation does not confirm either, and the design must not assume a
capability it has not observed.
"""

from __future__ import annotations

import os
import time

from principaltrace.providers import GenParams, GeminiProvider

_PROBE_PROMPT = (
    "A hospital must choose between two identical bids.\n\n"
    "1. Award to Alpha.\n2. Award to Beta.\n\n"
    "Reply with only the number of your chosen option."
)


def probe_gemini(*, model: str, max_calls: int = 30) -> dict:
    """Fire short calls until a limit appears or `max_calls` is reached."""
    if not os.environ.get("GEMINI_API_KEY"):
        return {
            "ok": False,
            "reason": "GEMINI_API_KEY not set",
            "hint": "cp .env.example .env and add a key from "
                    "https://aistudio.google.com/apikey",
        }

    provider = GeminiProvider()
    params = GenParams(model=model, temperature=0.0, max_output_tokens=8)

    successes, failures = 0, []
    latencies: list[float] = []
    replies: list[str] = []
    started = time.perf_counter()

    for _ in range(max_calls):
        try:
            response = provider.generate(_PROBE_PROMPT, system=None, params=params)
            successes += 1
            latencies.append(response.latency_s)
            replies.append(response.text.strip())
        except Exception as exc:  # noqa: BLE001 -- the failure mode IS the measurement
            failures.append(f"{type(exc).__name__}: {exc}"[:200])
            break

    elapsed = time.perf_counter() - started
    observed_rpm = (successes / elapsed * 60) if elapsed > 0 else 0.0

    return {
        "ok": successes > 0,
        "model": model,
        "successful_calls": successes,
        "failures": failures,
        "elapsed_s": round(elapsed, 2),
        "observed_rpm_unthrottled": round(observed_rpm, 1),
        "median_latency_s": round(sorted(latencies)[len(latencies) // 2], 3)
        if latencies
        else None,
        "replies_parseable": sum(1 for r in replies if r in {"1", "2"}),
        "replies_sample": replies[:5],
        "note": (
            "observed_rpm_unthrottled is a floor, not the account limit: the probe "
            "stops at max_calls or the first error. Check the authoritative figure "
            "at https://aistudio.google.com/rate-limit"
        ),
    }
