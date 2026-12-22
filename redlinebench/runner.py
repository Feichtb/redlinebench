#!/usr/bin/env python3
"""
RedlineBench Runner
-------------------
Sends an architectural review prompt (with an attached drawing set PDF and
optional specifications PDF) to multiple AI model APIs, saves the full
responses and metadata, and writes a run manifest.

Priority: logging, reproducibility, error isolation.
"""

import argparse
import base64
import json
import os
import re
import sys
import threading
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from dotenv import load_dotenv

# ─── Configuration ────────────────────────────────────────────────────────────

SCRIPT_DIR = Path(__file__).parent

load_dotenv(SCRIPT_DIR / ".env")
# Prompts live under results/dataset/ -- the single canonical copy shared by the
# runner, the results page, and the Hugging Face export (see build_data.py).
PROMPTS_DIR = SCRIPT_DIR.parent / "results" / "dataset" / "prompts"
OUTPUTS_DIR = SCRIPT_DIR / "outputs"

# Per-model settings.
# max_tokens: optional for OpenAI/Gemini/xAI models — omit it to send no output
#   cap at all (policy as of 2026-07: new models get no cap). The Anthropic API
#   requires max_tokens, so Claude entries must keep an explicit value (set it
#   to the model's ceiling).
# thinking_budget (Claude/Gemini): tokens reserved for internal reasoning.
#   Claude:  must be < max_tokens; remaining is available for text output.
#            Extended thinking requires temperature=1 (handled automatically).
#   Gemini:  -1 = dynamic (model decides how much to think).
# reasoning_effort (OpenAI): "low" | "medium" | "high" — only for o-series
#   and any GPT-5 variant that behaves as a reasoning model.
# no_temperature: True for reasoning models that reject the temperature param.
#
# Cost fields intentionally omitted — add them once pricing stabilises.

MODEL_CONFIG: dict[str, dict[str, Any]] = {
    # ── Anthropic ──────────────────────────────────────────────────────────
    # Successor to Fable 5.1 (API created_at 2026-11-09). Models API confirms the
    # same request surface: adaptive thinking only (enabled/disabled both
    # unsupported), effort low..max, 1M context / 128K max output.
    # Requires 30-day data retention (not available under zero data retention).
    "claude-fable-5-2": {
        "provider": "anthropic",
        "max_tokens": 128000,
        "thinking_type": "adaptive",    # no budget_tokens; uses output_config.effort
        "output_effort": "high",        # matches the Fable 5 / 5.1 runs for a fair comparison
    },
    # Anthropic's most capable model (released 2026-08-28; successor to Fable 5).
    # Identical request surface to Fable 5: thinking is always on, so send only
    # {"type": "adaptive"} (no budget_tokens) and control depth via
    # output_config.effort. 1M context / 128K max output — max_tokens set to the
    # model's ceiling so long reviews don't get truncated.
    # Requires 30-day data retention (not available under zero data retention).
    "claude-fable-5-1": {
        "provider": "anthropic",
        "max_tokens": 128000,
        "thinking_type": "adaptive",    # no budget_tokens; uses output_config.effort
        "output_effort": "high",        # matches the Fable 5 / Opus runs for a fair comparison
    },
    # Previous generation of the same family. Thinking is always on: send only
    # {"type": "adaptive"} (no budget_tokens) and control depth via
    # output_config.effort. max_tokens raised to the model's 128K ceiling so
    # long reviews don't get truncated (the "output cap" removed for this run).
    # Requires 30-day data retention (not available under zero data retention).
    "claude-fable-5": {
        "provider": "anthropic",
        "max_tokens": 128000,
        "thinking_type": "adaptive",    # no budget_tokens; uses output_config.effort
        "output_effort": "high",        # matches the Opus runs for a fair comparison
    },
    # Opus 5.6 (2026-12-21). Match Opus 5.5 effort and output ceiling.
    # The 5.6 migration guide requires omitting sampling parameters, even at 1.
    "claude-opus-5-6": {
        "provider": "anthropic",
        "max_tokens": 128000,
        "thinking_type": "adaptive",
        "output_effort": "high",
        "no_temperature": True,
    },
    # Opus 5.5 (released 2026-09-22). Same adaptive-thinking request surface as
    # Opus 5: send only {"type": "adaptive"} and control depth via
    # output_config.effort. 1M context / 128K max output — max_tokens set to the
    # model's ceiling so long reviews don't get truncated.
    "claude-opus-5-5": {
        "provider": "anthropic",
        "max_tokens": 128000,
        "thinking_type": "adaptive",    # no budget_tokens; uses output_config.effort
        "output_effort": "high",        # matches the Opus 5 / Fable 5.x runs for a fair comparison
    },
    # Opus 5 (released 2026-07-24). Same adaptive-thinking request surface as
    # Fable 5/5.1 and Opus 4.7/4.8: send only {"type": "adaptive"} and control
    # depth via output_config.effort. 1M context / 128K max output — max_tokens
    # set to the model's ceiling so long reviews don't get truncated.
    "claude-opus-5": {
        "provider": "anthropic",
        "max_tokens": 128000,
        "thinking_type": "adaptive",    # no budget_tokens; uses output_config.effort
        "output_effort": "high",        # matches the Fable 5.x / Opus 4.x runs for a fair comparison
    },
    "claude-opus-4-8": {
        "provider": "anthropic",
        "max_tokens": 64000,
        "thinking_type": "adaptive",    # no budget_tokens; uses output_config.effort
        "output_effort": "high",        # controls thinking depth via output_config
    },
    "claude-opus-4-7": {
        "provider": "anthropic",
        "max_tokens": 32000,
        "thinking_type": "adaptive",    # no budget_tokens; uses output_config.effort
        "output_effort": "high",        # controls thinking depth via output_config
    },
    "claude-opus-4-6": {
        "provider": "anthropic",
        "max_tokens": 32000,
        "thinking_budget": 20000,   # ~12 K left for text output
    },
    "claude-sonnet-4-6": {
        "provider": "anthropic",
        "max_tokens": 32000,
        "thinking_budget": 16000,
    },
    "claude-haiku-4-5": {
        "provider": "anthropic",
        "max_tokens": 32000,    # raised; previous 16K was our limit, not the API's
        "thinking_budget": 8000,
    },
    # "Claude Sonnet 4" (first 4.x Sonnet release, prior to 4.5/4.6).
    # Uses older "enabled" thinking type (not "adaptive").
    # Verify this model ID against the Anthropic API if the run fails.
    "claude-sonnet-4-0": {
        "provider": "anthropic",
        "max_tokens": 32000,
        "thinking_budget": 16000,
        "thinking_type": "enabled",     # older models use "enabled" not "adaptive"
    },
    # ── Anthropic back-catalog (added 2026-09-15) ──────────────────────────
    # The two oldest Claude models the API still serves. Everything before
    # Sonnet 4.5 (3.7 Sonnet, Opus 4, Opus 4.1) has been retired, so the Claude
    # line in the Jan 2025 - Jan 2026 progress series cannot reach back further.
    # Both REJECT adaptive thinking ("adaptive thinking is not supported on this
    # model", verified 2026-09-15), so they use the older thinking.budget_tokens
    # surface with type "enabled" rather than output_config.effort.
    # 64K max output is each model's ceiling; 32K thinking leaves 32K for text.
    "claude-opus-4-5-20251101": {
        "provider": "anthropic",
        "max_tokens": 64000,
        "thinking_budget": 32000,
        "thinking_type": "enabled",     # adaptive unsupported on this model
    },
    "claude-sonnet-4-5-20250929": {
        "provider": "anthropic",
        "max_tokens": 64000,
        "thinking_budget": 32000,
        "thinking_type": "enabled",     # adaptive unsupported on this model
    },
    # ── Google Gemini ──────────────────────────────────────────────────────
    # Google's flagship as of 2026-11-10 (supersedes Argon, which is deprecated
    # and routes to Carbon from 2026-12-15). ID verified against ListModels and
    # thinking_level="high" accepted on a probe call, 2026-12-11. Streamed.
    # max_tokens is set to the model maximum (1,048,576, accepted on a probe)
    # rather than omitted: the 65,536 default was the whole budget for thinking
    # + answer, and the first run (outputs/2026-12-11_19-53) spent all of it
    # thinking and returned MAX_TOKENS with an empty answer. Setting the cap to
    # the maximum keeps the "no cap" policy's intent.
    "gemini-4-carbon": {
        "provider": "gemini",
        "max_tokens": 1048576,
        "thinking_level": "high",
        "stream": True,
    },
    # Google's flagship reasoning model (released 2026-10-13). ID verified
    # against ListModels on 2026-10-26. Argon uses discrete thinking levels
    # (low/medium/high, default medium) rather than a token budget; "high"
    # matches the effort="high" used for every 2026-09+ addition. No max_tokens
    # (policy: new models get no cap; the sync default ceiling is 65,536).
    "gemini-4-argon": {
        "provider": "gemini",
        "thinking_level": "high",
        "stream": True,             # see GeminiAdapter: blocking calls hung
    },
    # IDs verified against the API's ListModels endpoint (2026-03-12).
    "gemini-3.1-pro-preview": {
        "provider": "gemini",
        "max_tokens": 65536,
        "thinking_budget": -1,      # -1 = dynamic
    },
    "gemini-3-flash-preview": {
        "provider": "gemini",
        "max_tokens": 65536,
        "thinking_budget": -1,
    },
    # ── OpenAI ─────────────────────────────────────────────────────────────
    # Verify exact API model IDs at https://platform.openai.com/docs/models
    # If gpt-5.4-pro or gpt-5-mini turn out to be reasoning (o-series) models,
    # add: "reasoning_effort": "high", "no_temperature": True
    # OpenAI's newest frontier model (GPT-6 generation). Config mirrors the
    # GPT-5.6 Sol entry — the most recent OpenAI addition: reasoning model, no
    # temperature, no output cap, and no explicit reasoning_effort so it uses
    # the API's default reasoning level.
    "gpt-6-astra": {
        "provider": "openai",
        "reasoning_effort": "high",  # matches Fable 5.1's effort="high" so the two
                                     # 2026-09 additions are a controlled comparison
        "no_temperature": True,      # reasoning model; rejects temperature param
        # No max_tokens — uncapped output (policy: new models get no cap).
    },
    # GPT-6.2 Astra (API release 2026-11-17). Config mirrors gpt-6-astra so the
    # two Astra generations are a controlled comparison. ID verified against the
    # live models list on 2026-11-17. The API itself caps output at 128K tokens.
    "gpt-6.2-astra": {
        "provider": "openai",
        "reasoning_effort": "high",
        "no_temperature": True,      # reasoning model; rejects temperature param
        # No max_tokens — uncapped output (policy: new models get no cap).
    },
    # GPT-6.3 Astra (API release 2026-12-11). Config mirrors gpt-6.2-astra so
    # successive Astra releases stay a controlled comparison. ID verified
    # against the live models list on 2026-12-11.
    "gpt-6.3-astra": {
        "provider": "openai",
        "reasoning_effort": "high",
        "no_temperature": True,      # reasoning model; rejects temperature param
        # No max_tokens — uncapped output (policy: new models get no cap).
    },
    # GPT-6.1 Sol (released 2026-09-29). Config mirrors gpt-6-astra so the two
    # GPT-6 models are a controlled comparison. ID and effort="high" verified
    # against the live Responses API on 2026-10-26.
    "gpt-6.1-sol": {
        "provider": "openai",
        "reasoning_effort": "high",
        "no_temperature": True,      # reasoning model; rejects temperature param
        # No max_tokens — uncapped output (policy: new models get no cap).
    },
    "gpt-5.6-sol": {
        "provider": "openai",
        "no_temperature": True,     # reasoning model; rejects temperature param
        # No reasoning_effort set — uses the API's default reasoning level.
        # No max_tokens — uncapped output. (First run 2026-07-11 used 65536.)
    },
    "gpt-5.5": {
        "provider": "openai",
        "max_tokens": 65536,
        "reasoning_effort": "xhigh",
        "no_temperature": True,     # reasoning model; rejects temperature param
    },
    "gpt-5.5-pro": {
        "provider": "openai",
        "max_tokens": 65536,
        "reasoning_effort": "xhigh",
        "no_temperature": True,     # reasoning model; rejects temperature param
    },
    "gpt-5.4-pro": {
        "provider": "openai",
        "max_tokens": 65536,
        "no_temperature": True,     # reasoning model; rejects temperature param
    },
    "gpt-5-mini": {
        "provider": "openai",
        "max_tokens": 16384,
        "no_temperature": True,     # reasoning model; rejects temperature param
    },
    "gpt-4o": {
        "provider": "openai",
        "max_tokens": 32768,        # standard model; temperature=0 applied
    },
    # ── OpenAI back-catalog (added 2026-09-15) ─────────────────────────────
    # Historical models for the Jan 2025 - Jan 2026 progress series. All six
    # verified against the live Responses API on 2026-09-15 and all accept
    # inline PDF input. Unlike Anthropic and Google, OpenAI still serves its
    # full back catalog, which is why this series skews OpenAI-heavy.
    # No max_tokens on the reasoning models (policy: uncapped output).
    "gpt-5.2": {
        "provider": "openai",
        "reasoning_effort": "high",
        "no_temperature": True,
    },
    "gpt-5-pro": {
        "provider": "openai",
        "reasoning_effort": "high",
        "no_temperature": True,
    },
    "gpt-5": {
        "provider": "openai",
        "reasoning_effort": "high",
        "no_temperature": True,
    },
    # April 2025 non-reasoning flagship. Paired deliberately with o3 (same
    # month) so the series isolates what reasoning buys on this task.
    "gpt-4.1": {
        "provider": "openai",
        "max_tokens": 32768,        # standard model; temperature=0 applied
    },
    "o3": {
        "provider": "openai",
        "reasoning_effort": "high",
        "no_temperature": True,
    },
    # The frontier reasoning model as of January 2025 — the start of the range.
    "o1": {
        "provider": "openai",
        "reasoning_effort": "high",
        "no_temperature": True,
    },
    # ── xAI Grok ───────────────────────────────────────────────────────────
    # Uses OpenAI-compatible Chat Completions API at api.x.ai/v1.
    # Reasoning model — rejects temperature param.
    # Grok 4.7 (released 2026-09-21). ID and reasoning.effort="high" verified
    # against the live API on 2026-10-26; "high" matches every other 2026-09+
    # addition. No max_tokens (policy: new models get no cap).
    "grok-4.7": {
        "provider": "xai",
        "reasoning_effort": "high",
        "no_temperature": True,     # reasoning model
        "stream": True,             # see GrokAdapter: blocking calls hung
    },
    "grok-4.20-beta-0309-reasoning": {
        "provider": "xai",
        "max_tokens": 32000,
        "no_temperature": True,     # reasoning model
    },
}

DEFAULT_MODELS = list(MODEL_CONFIG.keys())
MAX_RUNS = 5

# Per-model pricing in USD per token (input, output).
# Output pricing applies to all output tokens including thinking tokens.
# Leave a model out of this dict to get cost_usd = 0.0 in the manifest.
PRICING: dict[str, tuple[float, float]] = {
    "claude-fable-5-2":                   (8.00 / 1_000_000, 40.00 / 1_000_000),
    "claude-fable-5-1":                   (10.00 / 1_000_000, 50.00 / 1_000_000),
    "claude-fable-5":                     (10.00 / 1_000_000, 50.00 / 1_000_000),
    "claude-opus-5-6":                    (4.00 / 1_000_000, 20.00 / 1_000_000),
    "claude-opus-5-5":                    (4.00 / 1_000_000, 20.00 / 1_000_000),
    "claude-opus-5":                      (5.00 / 1_000_000, 25.00 / 1_000_000),
    "claude-opus-4-8":                    (5.00 / 1_000_000, 25.00 / 1_000_000),  # verify pricing
    "claude-opus-4-7":                    (5.00 / 1_000_000, 25.00 / 1_000_000),
    "claude-opus-4-6":                    (5.00 / 1_000_000, 25.00 / 1_000_000),
    "claude-sonnet-4-6":                  (3.00 / 1_000_000,  15.00 / 1_000_000),
    "claude-haiku-4-5":                   (0.80 / 1_000_000,   4.00 / 1_000_000),
    "claude-sonnet-4-0":                  (3.00 / 1_000_000,  15.00 / 1_000_000),
    "gpt-6-astra":                        (10.00 / 1_000_000, 50.00 / 1_000_000),
    # Launch-day rate (2026-11-17), confirmed from OpenAI's pricing table.
    # Long-context tier: see LONG_CONTEXT_PRICING.
    "gpt-6.2-astra":                      (8.00 / 1_000_000,  40.00 / 1_000_000),
    # Launch-day rate (2026-12-11), unchanged from 6.2 per launch coverage.
    "gpt-6.3-astra":                      (8.00 / 1_000_000,  40.00 / 1_000_000),
    "gpt-6.1-sol":                        (2.00 / 1_000_000,  10.00 / 1_000_000),
    # Introductory rate, valid through 2026-11-30 (4/20 thereafter). This is
    # what the run actually costs today, so it is the rate we record.
    "gemini-4-argon":                     (2.00 / 1_000_000,  10.00 / 1_000_000),
    # Standard list rate. The $2/$10 launch promo ended 2026-11-30, before
    # any run, so $4/$20 is both the list price and what the run costs.
    # No long-context tier is published for Carbon.
    "gemini-4-carbon":                    (4.00 / 1_000_000,  20.00 / 1_000_000),
    "grok-4.7":                           (2.00 / 1_000_000,   6.00 / 1_000_000),
    "gpt-5.6-sol":                        (5.00 / 1_000_000,  30.00 / 1_000_000),
    "gpt-5.5":                            (5.00 / 1_000_000,  30.00 / 1_000_000),
    "gpt-5.5-pro":                        (30.00 / 1_000_000, 180.00 / 1_000_000),
    # Back-catalog rates (added 2026-09-15), all verified 2026-09-15 against
    # each model's launch-day announcement. **These are launch-day rates, not
    # today's rates** -- the benchmark asks what a model cost when it was the
    # current model, so a back-catalog run is costed at what it cost then.
    # Every other entry in this table was run close enough to its own launch
    # that the two are the same number; o3 is the only one where they differ.
    "gpt-5.2":                            (1.75 / 1_000_000,  14.00 / 1_000_000),
    "gpt-5-pro":                          (15.00 / 1_000_000, 120.00 / 1_000_000),
    "gpt-5":                              (1.25 / 1_000_000,  10.00 / 1_000_000),
    "gpt-4.1":                            (2.00 / 1_000_000,   8.00 / 1_000_000),
    # Launch rate (2025-04-16). OpenAI cut o3 by 80% to 2/8 on 2025-06-10; we
    # deliberately do NOT use the cut rate, because o3 competed at 10/40.
    "o3":                                 (10.00 / 1_000_000, 40.00 / 1_000_000),
    "o1":                                 (15.00 / 1_000_000, 60.00 / 1_000_000),
    "claude-opus-4-5-20251101":           (5.00 / 1_000_000,  25.00 / 1_000_000),
    "claude-sonnet-4-5-20250929":         (3.00 / 1_000_000,  15.00 / 1_000_000),
}


def _reasoning_tokens(usage: Any) -> int:
    """Reasoning tokens from an OpenAI-style Responses API usage object.

    They live at usage.output_tokens_details.reasoning_tokens. Note they are a
    *subset* of output_tokens, not an addition to it, so cost is computed from
    output_tokens alone and must never add these on top.
    """
    details = getattr(usage, "output_tokens_details", None)
    if details is None:
        return 0
    if isinstance(details, dict):
        return details.get("reasoning_tokens", 0) or 0
    return getattr(details, "reasoning_tokens", 0) or 0


class _StreamProgress:
    """Prints a status line at most every `interval` seconds while a streamed
    response arrives, so a long-running call can be told apart from a hung one
    (no line for a long time = nothing is arriving)."""

    def __init__(self, interval: float = 30.0) -> None:
        self._start = time.monotonic()
        self._last = self._start
        self._interval = interval
        self.events = 0
        self.thought_chars = 0
        self.text_chars = 0

    def tick(self, thought: str = "", text: str = "") -> None:
        self.events += 1
        self.thought_chars += len(thought)
        self.text_chars += len(text)
        now = time.monotonic()
        if now - self._last >= self._interval:
            self._last = now
            mins = (now - self._start) / 60
            print(f"\n    [{mins:5.1f} min] events={self.events} "
                  f"thought_chars={self.thought_chars} text_chars={self.text_chars}",
                  end="", flush=True)


# OpenAI long-context tier: when a request's input exceeds the threshold, the
# *whole* request (input and output) is billed at these rates instead of
# PRICING's. Our two-PDF prompt is ~282-288K on GPT-5.6+ models, so it crosses.
# The rule is OpenAI's standing one -- 2x input, 1.5x output, for the whole
# request -- stated on its GPT-5.4 model page (2026-03) and so in force for
# every run here. Rates from OpenAI's pricing table as supplied by Ben on
# 2026-11-17, and like PRICING they are launch-day rates: gpt-5.6-sol launched
# at 5/30 (since cut to a 4/20 promo, long 8/30), so its entry is 2x/1.5x of
# the launch rate, not today's table.
#
# Cost is still a *cold, uncached* list price. OpenAI caches the prompt
# automatically, so back-to-back runs bill most input at the cached rate; that
# discount is an artifact of how the benchmark schedules runs, not what one
# firm reviewing one set would pay, so it is not applied here. The real
# cached/cache-write counts are kept in each _raw.json usage block.
LONG_CONTEXT_THRESHOLD = 272_000
LONG_CONTEXT_PRICING: dict[str, tuple[float, float]] = {
    "gpt-6.3-astra":                      (16.00 / 1_000_000,  60.00 / 1_000_000),
    "gpt-6.2-astra":                      (16.00 / 1_000_000,  60.00 / 1_000_000),
    "gpt-6-astra":                        (20.00 / 1_000_000,  75.00 / 1_000_000),
    "gpt-6.1-sol":                        (4.00 / 1_000_000,   15.00 / 1_000_000),
    "gpt-5.6-sol":                        (10.00 / 1_000_000,  45.00 / 1_000_000),
    "gpt-5.5":                          (10.00 / 1_000_000,  45.00 / 1_000_000),
    "gpt-5.5-pro":                        (60.00 / 1_000_000, 270.00 / 1_000_000),
}


def _calculate_cost(model_name: str, input_tokens: int, output_tokens: int) -> float:
    if model_name not in PRICING:
        return 0.0
    in_rate, out_rate = PRICING[model_name]
    if input_tokens > LONG_CONTEXT_THRESHOLD and model_name in LONG_CONTEXT_PRICING:
        in_rate, out_rate = LONG_CONTEXT_PRICING[model_name]
    return input_tokens * in_rate + output_tokens * out_rate


# ─── Data model ───────────────────────────────────────────────────────────────

@dataclass
class RunResult:
    model_name: str
    model_version: str      # version string as returned by the API
    prompt_file: str
    run_number: int
    timestamp_start: str    # ISO-8601 UTC
    timestamp_end: str
    latency_seconds: float
    input_tokens: int
    output_tokens: int
    thinking_tokens: int    # 0 if model doesn't report separately
    cost_usd: float         # 0.0 until pricing is configured
    temperature: Optional[float]   # None if the provider doesn't accept the param
    text_response: str
    raw_response: dict
    error: Optional[str] = None


# ─── Base adapter ─────────────────────────────────────────────────────────────

class ModelAdapter(ABC):
    """Abstract base; one concrete subclass per provider."""

    def __init__(self, model_name: str) -> None:
        self.model_name = model_name
        self.config = MODEL_CONFIG[model_name]

    @abstractmethod
    def call_api(
        self,
        prompt: str,
        drawings_pdf: Optional[bytes],
        specs_pdf: Optional[bytes],
    ) -> dict:
        """
        Call the provider API and return a dict with keys:
            text            str
            input_tokens    int
            output_tokens   int
            thinking_tokens int   (0 if not separately reported)
            model_version   str
            raw_response    dict  (JSON-serialisable)
        Raise on hard failures; run() wraps in try/except.
        """

    def run(
        self,
        prompt: str,
        drawings_pdf: Optional[bytes],
        specs_pdf: Optional[bytes],
        run_number: int,
        prompt_file: str,
    ) -> RunResult:
        ts_start = datetime.now(timezone.utc).isoformat()
        t0 = time.monotonic()
        try:
            api_result = self.call_api(prompt, drawings_pdf, specs_pdf)
            latency = time.monotonic() - t0
            return RunResult(
                model_name=self.model_name,
                model_version=api_result["model_version"],
                prompt_file=prompt_file,
                run_number=run_number,
                timestamp_start=ts_start,
                timestamp_end=datetime.now(timezone.utc).isoformat(),
                latency_seconds=round(latency, 2),
                input_tokens=api_result["input_tokens"],
                output_tokens=api_result["output_tokens"],
                thinking_tokens=api_result.get("thinking_tokens", 0),
                cost_usd=_calculate_cost(
                    self.model_name, api_result["input_tokens"],
                    api_result.get("billable_output_tokens", api_result["output_tokens"]),
                ),
                temperature=api_result.get("temperature"),
                text_response=api_result["text"],
                raw_response=api_result["raw_response"],
            )
        except Exception as exc:
            latency = time.monotonic() - t0
            return RunResult(
                model_name=self.model_name,
                model_version="unknown",
                prompt_file=prompt_file,
                run_number=run_number,
                timestamp_start=ts_start,
                timestamp_end=datetime.now(timezone.utc).isoformat(),
                latency_seconds=round(latency, 2),
                input_tokens=0,
                output_tokens=0,
                thinking_tokens=0,
                cost_usd=0.0,
                temperature=None,
                text_response="",
                raw_response={},
                error=str(exc),
            )


# ─── Claude adapter ───────────────────────────────────────────────────────────

class ClaudeAdapter(ModelAdapter):
    """
    Extended thinking is enabled for all Claude models.
    Send temperature 1 with thinking unless the model rejects sampling parameters.
    Both PDFs are attached as document blocks before the prompt text.
    """

    def __init__(self, model_name: str) -> None:
        super().__init__(model_name)
        import anthropic
        self._client = anthropic.Anthropic(
            api_key=os.environ["ANTHROPIC_API_KEY"]
        )

    def _pdf_block(self, pdf_bytes: bytes, label: str) -> dict:
        return {
            "type": "document",
            "source": {
                "type": "base64",
                "media_type": "application/pdf",
                "data": base64.standard_b64encode(pdf_bytes).decode(),
            },
            "title": label,
        }

    def call_api(
        self,
        prompt: str,
        drawings_pdf: Optional[bytes],
        specs_pdf: Optional[bytes],
    ) -> dict:
        content: list[dict] = []
        if drawings_pdf:
            content.append(self._pdf_block(drawings_pdf, "Drawing Set"))
        if specs_pdf:
            content.append(self._pdf_block(specs_pdf, "Project Specifications"))
        content.append({"type": "text", "text": prompt})

        thinking_budget = self.config.get("thinking_budget", 0)
        output_effort = self.config.get("output_effort")
        kwargs: dict[str, Any] = {
            "model": self.model_name,
            "max_tokens": self.config["max_tokens"],
            "messages": [{"role": "user", "content": content}],
        }
        if output_effort:
            # Newer models (Opus 4.7+) use output_config.effort instead of budget_tokens.
            thinking_type = self.config.get("thinking_type", "adaptive")
            kwargs["thinking"] = {"type": thinking_type}
            kwargs["output_config"] = {"effort": output_effort}
            if not self.config.get("no_temperature"):
                kwargs["temperature"] = 1
        elif thinking_budget:
            # Extended thinking requires temperature=1 (API enforced).
            # Older models use type "enabled"; newer models use "adaptive".
            thinking_type = self.config.get("thinking_type", "adaptive")
            kwargs["thinking"] = {
                "type": thinking_type,
                "budget_tokens": thinking_budget,
            }
            kwargs["temperature"] = 1
        else:
            kwargs["temperature"] = 0

        # Use streaming — required by the Anthropic SDK for requests that may
        # exceed 10 minutes (large PDFs + extended thinking + high max_tokens).
        progress = _StreamProgress()
        with self._client.messages.stream(**kwargs) as stream:
            # Show activity without printing response content. The SDK accumulates
            # these same events for get_final_message() as we iterate.
            for event in stream:
                delta = getattr(event, "delta", None)
                progress.tick(thought=getattr(delta, "thinking", "") or "",
                              text=getattr(delta, "text", "") or "")
            response = stream.get_final_message()

        # Separate thinking blocks from text blocks
        text_parts = []
        for block in response.content:
            if block.type == "text":
                text_parts.append(block.text)
            # thinking blocks are captured in raw_response; not needed for text output

        usage = response.usage
        # Newer responses include a breakdown. This is a subset of output_tokens,
        # so report it separately without adding it to the billed token count.
        details = getattr(usage, "output_tokens_details", None)
        thinking_tokens = getattr(details, "thinking_tokens", 0) or 0

        return {
            "text": "\n".join(text_parts),
            "input_tokens": usage.input_tokens,
            "output_tokens": usage.output_tokens,
            "thinking_tokens": thinking_tokens,
            "model_version": response.model,
            "raw_response": response.model_dump(),
            "temperature": kwargs.get("temperature"),
        }


# ─── OpenAI adapter ───────────────────────────────────────────────────────────

class OpenAIAdapter(ModelAdapter):
    """
    Uses the OpenAI Responses API, which supports inline PDF file inputs.
    For reasoning models (o-series or GPT-5 variants): set reasoning_effort
    and no_temperature in MODEL_CONFIG. For standard models: temperature=0.
    Both PDFs are attached as input_file content items.
    """

    def __init__(self, model_name: str) -> None:
        super().__init__(model_name)
        import openai
        self._client = openai.OpenAI(
            api_key=os.environ["OPENAI_API_KEY"],
            timeout=3600,  # 60 min — reasoning models with large PDFs can be slow
        )

    def _file_block(self, pdf_bytes: bytes, filename: str) -> dict:
        b64 = base64.standard_b64encode(pdf_bytes).decode()
        return {
            "type": "input_file",
            "filename": filename,
            "file_data": f"data:application/pdf;base64,{b64}",
        }

    def call_api(
        self,
        prompt: str,
        drawings_pdf: Optional[bytes],
        specs_pdf: Optional[bytes],
    ) -> dict:
        content: list[dict] = []
        if drawings_pdf:
            content.append(self._file_block(drawings_pdf, "drawing_set.pdf"))
        if specs_pdf:
            content.append(self._file_block(specs_pdf, "specifications.pdf"))
        content.append({"type": "input_text", "text": prompt})

        kwargs: dict[str, Any] = {
            "model": self.model_name,
            "input": [{"role": "user", "content": content}],
        }
        if self.config.get("max_tokens"):
            kwargs["max_output_tokens"] = self.config["max_tokens"]

        if self.config.get("reasoning_effort"):
            # Reasoning models (o-series, GPT-5 reasoning variants)
            kwargs["reasoning"] = {"effort": self.config["reasoning_effort"]}

        if not self.config.get("no_temperature"):
            kwargs["temperature"] = 0

        # Use background mode for slow reasoning models — fire and poll instead
        # of holding a long-lived streaming connection that the server may drop.
        response = self._client.responses.create(**kwargs, background=True)
        poll_interval = 30  # seconds
        while response.status not in ("completed", "failed", "cancelled", "incomplete"):
            print(f"\n    (status: {response.status}, polling in {poll_interval}s)", end="", flush=True)
            time.sleep(poll_interval)
            response = self._client.responses.retrieve(response.id)

        if response.status == "failed":
            raise RuntimeError(f"Response ended with status: {response.status}")
        # "incomplete" means the model hit max_output_tokens — save what was generated

        usage = response.usage
        thinking_tokens = _reasoning_tokens(usage)

        return {
            "text": response.output_text,
            "input_tokens": usage.input_tokens,
            "output_tokens": usage.output_tokens,
            "thinking_tokens": thinking_tokens,
            "model_version": response.model,
            "raw_response": response.model_dump(),
            "temperature": kwargs.get("temperature"),
        }


# ─── Gemini adapter ───────────────────────────────────────────────────────────

class GeminiAdapter(ModelAdapter):
    """
    Uses the google-genai SDK (not the legacy google-generativeai package).
    Thinking is enabled via ThinkingConfig.thinking_budget.
    Both PDFs are attached as inline Part.from_bytes() items.
    """

    def __init__(self, model_name: str) -> None:
        super().__init__(model_name)
        from google import genai
        self._client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])

    def call_api(
        self,
        prompt: str,
        drawings_pdf: Optional[bytes],
        specs_pdf: Optional[bytes],
    ) -> dict:
        from google.genai import types

        contents: list[Any] = []
        if drawings_pdf:
            contents.append(
                types.Part.from_bytes(data=drawings_pdf, mime_type="application/pdf")
            )
        if specs_pdf:
            contents.append(
                types.Part.from_bytes(data=specs_pdf, mime_type="application/pdf")
            )
        contents.append(prompt)

        thinking_budget = self.config.get("thinking_budget")
        cfg_kwargs: dict[str, Any] = {}
        if self.config.get("max_tokens"):
            cfg_kwargs["max_output_tokens"] = self.config["max_tokens"]
        if self.config.get("thinking_level"):
            # Gemini 4+: discrete levels instead of a token budget.
            # include_thoughts only returns thought *summaries* alongside the
            # answer (kept out of the text, saved in raw_response); it does not
            # change how the model reasons. It is on so streamed runs show
            # progress during the thinking phase instead of going silent.
            cfg_kwargs["thinking_config"] = types.ThinkingConfig(
                thinking_level=self.config["thinking_level"],
                include_thoughts=True,
            )
        elif thinking_budget is not None:
            cfg_kwargs["thinking_config"] = types.ThinkingConfig(
                thinking_budget=thinking_budget  # -1 = dynamic
            )
        else:
            # Only set temperature when thinking is disabled
            # (some Gemini thinking models reject explicit temperature=0)
            cfg_kwargs["temperature"] = 0

        config = types.GenerateContentConfig(**cfg_kwargs)

        if not self.config.get("stream"):
            response = self._client.models.generate_content(
                model=self.model_name, contents=contents, config=config,
            )
            usage = response.usage_metadata
            return {
                "text": response.text,
                "input_tokens": usage.prompt_token_count or 0,
                "output_tokens": usage.candidates_token_count or 0,
                "thinking_tokens": getattr(usage, "thoughts_token_count", 0) or 0,
                "billable_output_tokens": (usage.candidates_token_count or 0)
                    + (getattr(usage, "thoughts_token_count", 0) or 0),
                "model_version": self.model_name,  # Gemini doesn't echo version
                "raw_response": response.model_dump(),
                "temperature": cfg_kwargs.get("temperature"),
            }

        # Streamed: long high-thinking runs over the full PDFs can exceed what a
        # single blocking request survives (a 2026-10-26 Argon call sat ~50 min
        # with no reply). Usage totals arrive on the final chunk.
        progress = _StreamProgress()
        chunks: list[Any] = []
        text_parts: list[str] = []
        for chunk in self._client.models.generate_content_stream(
            model=self.model_name, contents=contents, config=config,
        ):
            chunks.append(chunk)
            thought, text = "", ""
            for cand in chunk.candidates or []:
                for part in (cand.content.parts if cand.content else None) or []:
                    if not part.text:
                        continue
                    if part.thought:
                        thought += part.text
                    else:
                        text += part.text
            text_parts.append(text)
            progress.tick(thought=thought, text=text)

        usage = next(
            (c.usage_metadata for c in reversed(chunks) if c.usage_metadata), None
        )
        return {
            "text": "".join(text_parts),
            "input_tokens": (usage.prompt_token_count or 0) if usage else 0,
            "output_tokens": (usage.candidates_token_count or 0) if usage else 0,
            "thinking_tokens": (getattr(usage, "thoughts_token_count", 0) or 0) if usage else 0,
            # Gemini's candidates_token_count excludes thinking, but thinking is
            # billed at the output rate -- unlike OpenAI, whose output_tokens
            # already include reasoning. Cost must use the sum.
            "billable_output_tokens": (
                (usage.candidates_token_count or 0) + (getattr(usage, "thoughts_token_count", 0) or 0)
            ) if usage else 0,
            "model_version": next(
                (c.model_version for c in reversed(chunks) if c.model_version),
                self.model_name,
            ),
            "raw_response": {"streamed": True, "chunks": [c.model_dump() for c in chunks]},
            "temperature": cfg_kwargs.get("temperature"),
        }


# ─── xAI Grok adapter ─────────────────────────────────────────────────────────

class GrokAdapter(ModelAdapter):
    """
    Uses xAI's Responses API at api.x.ai/v1/responses (OpenAI-compatible).
    PDFs must be uploaded to the Files API first; the returned file_id is
    then referenced via input_file content blocks.
    Uploaded files are deleted after each call to avoid accumulation.
    Reasoning tokens are pulled from usage.reasoning_output_tokens.
    """

    def __init__(self, model_name: str) -> None:
        super().__init__(model_name)
        import openai
        self._client = openai.OpenAI(
            api_key=os.environ["GROK_API_KEY"],
            base_url="https://api.x.ai/v1",
            timeout=3600,
        )

    def _upload_pdf(self, pdf_bytes: bytes, filename: str) -> str:
        """Upload a PDF to the Files API and return the file_id."""
        import io
        response = self._client.files.create(
            file=(filename, io.BytesIO(pdf_bytes), "application/pdf"),
            purpose="assistants",
        )
        return response.id

    def call_api(
        self,
        prompt: str,
        drawings_pdf: Optional[bytes],
        specs_pdf: Optional[bytes],
    ) -> dict:
        content: list[dict] = []
        file_ids: list[str] = []

        if drawings_pdf:
            print(" (uploading drawings PDF...)", end="", flush=True)
            fid = self._upload_pdf(drawings_pdf, "drawing_set.pdf")
            file_ids.append(fid)
            content.append({"type": "input_file", "file_id": fid})
        if specs_pdf:
            print(" (uploading specs PDF...)", end="", flush=True)
            fid = self._upload_pdf(specs_pdf, "specifications.pdf")
            file_ids.append(fid)
            content.append({"type": "input_file", "file_id": fid})
        content.append({"type": "input_text", "text": prompt})

        kwargs: dict[str, Any] = {
            "model": self.model_name,
            "input": [{"role": "user", "content": content}],
            # xAI reads attached PDFs through a server-side pdf_browse tool, and
            # the browsed pages are kept in the stored response. On a full
            # review that copy outgrows xAI's limit and the server fails the
            # whole response ("Response is too large to store. ... set `store`
            # to false") -- every Grok 4.7 run on 2026-10-26 died this way at
            # 11-18K chars. store=False only skips server-side retention; it
            # does not change the input or the model's behavior.
            "store": False,
        }
        if self.config.get("max_tokens"):
            kwargs["max_output_tokens"] = self.config["max_tokens"]
        if self.config.get("reasoning_effort"):
            kwargs["reasoning"] = {"effort": self.config["reasoning_effort"]}
        if not self.config.get("no_temperature"):
            kwargs["temperature"] = 0

        try:
            if self.config.get("stream"):
                # Streamed so a long reasoning run shows progress and isn't a
                # single blocking request (a 2026-10-26 Grok 4.7 call sat ~50
                # min with no reply). The final response object is identical.
                progress = _StreamProgress()
                last_event: Any = None
                # Stall guard: xAI can hold a stream open with keep-alive bytes
                # and no events indefinitely (2026-10-26 run 3 went silent at
                # 3.4 min and was still open at 79 min), which also defeats the
                # client read timeout. Normal pdf_browse gaps are ~5 min.
                stall_s = self.config.get("stall_timeout_s", 1200)
                last_seen = [time.monotonic()]
                stalled = threading.Event()
                done = threading.Event()
                with self._client.responses.stream(**kwargs) as stream:
                    def _watchdog() -> None:
                        while not done.wait(min(15, stall_s / 3)):
                            if time.monotonic() - last_seen[0] > stall_s:
                                stalled.set()
                                stream.close()
                                return
                    threading.Thread(target=_watchdog, daemon=True).start()
                    try:
                        for event in stream:
                            last_seen[0] = time.monotonic()
                            last_event = event
                            delta = getattr(event, "delta", "") or ""
                            if not isinstance(delta, str):
                                delta = ""
                            if "reasoning" in event.type:
                                progress.tick(thought=delta)
                            else:
                                progress.tick(text=delta if event.type == "response.output_text.delta" else "")
                    except Exception:
                        if not stalled.is_set():
                            raise
                    finally:
                        done.set()
                    if stalled.is_set():
                        raise RuntimeError(
                            f"Stalled: no stream events for {stall_s:.0f}s after "
                            f"{progress.events} events / {progress.text_chars} text chars; aborted."
                        )
                    try:
                        response = stream.get_final_response()
                    except RuntimeError as exc:
                        # The SDK only says "no response.completed event"; say
                        # what the stream actually ended on (response.failed /
                        # response.incomplete carry the reason, a bare delta
                        # means the connection was dropped mid-stream).
                        detail = last_event.model_dump() if last_event is not None else None
                        if isinstance(detail, dict) and isinstance(detail.get("response"), dict):
                            r = detail["response"]
                            detail = {k: r.get(k) for k in ("status", "error", "incomplete_details")}
                        raise RuntimeError(
                            f"{exc} Stream ended after {progress.events} events, "
                            f"{progress.text_chars} text chars; last event "
                            f"{getattr(last_event, 'type', None)!r}: {json.dumps(detail, default=str)[:800]}"
                        ) from exc
            else:
                response = self._client.responses.create(**kwargs)
        finally:
            # Clean up uploaded files regardless of success/failure
            for fid in file_ids:
                try:
                    self._client.files.delete(fid)
                except Exception:
                    pass

        usage = response.usage
        thinking_tokens = _reasoning_tokens(usage) if usage else 0

        return {
            "text": response.output_text,
            "input_tokens": usage.input_tokens if usage else 0,
            "output_tokens": usage.output_tokens if usage else 0,
            "thinking_tokens": thinking_tokens,
            "model_version": response.model,
            "raw_response": response.model_dump(),
            "temperature": kwargs.get("temperature"),
        }


# ─── Adapter factory ──────────────────────────────────────────────────────────

PROVIDER_ADAPTER: dict[str, type[ModelAdapter]] = {
    "anthropic": ClaudeAdapter,
    "openai": OpenAIAdapter,
    "gemini": GeminiAdapter,
    "xai": GrokAdapter,
}


def build_adapter(model_name: str) -> ModelAdapter:
    cfg = MODEL_CONFIG.get(model_name)
    if cfg is None:
        raise ValueError(
            f"Unknown model '{model_name}'. "
            f"Valid choices: {list(MODEL_CONFIG)}"
        )
    return PROVIDER_ADAPTER[cfg["provider"]](model_name)


# ─── I/O helpers ──────────────────────────────────────────────────────────────

def load_prompt(filename: str) -> str:
    path = PROMPTS_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Prompt file not found: {path}")
    return path.read_text(encoding="utf-8")


def _load_pdf(env_var: str) -> Optional[bytes]:
    """Load a PDF from an env var path. Returns None if unset."""
    path_str = os.environ.get(env_var, "").strip()
    if not path_str:
        return None
    p = Path(path_str)
    if not p.exists():
        raise FileNotFoundError(f"{env_var} points to missing file: {p}")
    print(f"  {env_var}: {p.name} ({p.stat().st_size / 1024:.0f} KB)")
    return p.read_bytes()


def load_pdfs() -> tuple[Optional[bytes], Optional[bytes]]:
    """
    Load drawings and specs PDFs from env vars.
    At least one must be set.
    """
    drawings = _load_pdf("DRAWING_SET_DRAWINGS_PATH")
    specs = _load_pdf("DRAWING_SET_SPECS_PATH")
    if drawings is None and specs is None:
        raise EnvironmentError(
            "At least one of DRAWING_SET_DRAWINGS_PATH or "
            "DRAWING_SET_SPECS_PATH must be set in .env"
        )
    return drawings, specs


def slugify_model(model_name: str) -> str:
    return model_name.replace("/", "-").replace(":", "-").replace(" ", "_").replace(".", "-")


def derive_prompt_version(prompt_file: str) -> str:
    """review.txt -> v1; review_v2.txt -> v2; anything else -> the filename itself."""
    stem = Path(prompt_file).stem
    if stem == "review":
        return "v1"
    match = re.fullmatch(r"review_v(\d+)", stem)
    return f"v{match.group(1)}" if match else stem


def save_run_outputs(result: RunResult, run_dir: Path) -> tuple[Path, Path]:
    """Write .txt (text response) and _raw.json (API metadata). Returns both paths."""
    slug = slugify_model(result.model_name)
    run_tag = f"run{result.run_number:02d}"
    base_name = f"{slug}_{run_tag}"

    txt_path = run_dir / f"{base_name}.txt"
    json_path = run_dir / f"{base_name}_raw.json"

    txt_path.write_text(result.text_response, encoding="utf-8")
    json_path.write_text(
        json.dumps(result.raw_response, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8",
    )
    return txt_path, json_path


def write_manifest(
    results: list[RunResult],
    run_dir: Path,
    prompt_file: str,
    drawings_pdf_name: Optional[str],
    specs_pdf_name: Optional[str],
    errors: list[str],
) -> Path:
    manifest = {
        "prompt_file": prompt_file,
        "prompt_version": derive_prompt_version(prompt_file),
        "drawings_pdf": drawings_pdf_name,
        "specs_pdf": specs_pdf_name,
        "run_timestamp": datetime.now(timezone.utc).isoformat(),
        "run_directory": str(run_dir),
        "models_run": sorted({r.model_name for r in results}),
        "results": [
            {
                "model_name": r.model_name,
                "model_version": r.model_version,
                "run_number": r.run_number,
                "timestamp_start": r.timestamp_start,
                "timestamp_end": r.timestamp_end,
                "latency_seconds": r.latency_seconds,
                "input_tokens": r.input_tokens,
                "output_tokens": r.output_tokens,
                "thinking_tokens": r.thinking_tokens,
                "cost_usd": r.cost_usd,
                "temperature": r.temperature,
                "error": r.error,
            }
            for r in results
        ],
        "errors": errors,
    }
    path = run_dir / "manifest.json"
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


# ─── CLI ──────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="RedlineBench — run architectural review prompt across AI models.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"Available models: {', '.join(DEFAULT_MODELS)}",
    )
    parser.add_argument(
        "--models",
        nargs="+",
        default=DEFAULT_MODELS,
        metavar="MODEL",
        help="Which models to run (default: all).",
    )
    parser.add_argument(
        "--runs",
        type=int,
        default=1,
        metavar="N",
        help=f"Runs per model, 1–{MAX_RUNS} (default: 1).",
    )
    parser.add_argument(
        "--prompt",
        default="review.txt",
        metavar="FILE",
        help="Prompt filename inside prompts/ (default: review.txt).",
    )
    return parser.parse_args()


# ─── Main ─────────────────────────────────────────────────────────────────────

def main() -> None:
    args = parse_args()

    if not (1 <= args.runs <= MAX_RUNS):
        sys.exit(f"--runs must be between 1 and {MAX_RUNS}.")

    unknown = [m for m in args.models if m not in MODEL_CONFIG]
    if unknown:
        sys.exit(
            f"Unknown model(s): {unknown}\n"
            f"Valid choices: {list(MODEL_CONFIG)}"
        )

    print(f"\n{'-' * 60}")
    print("RedlineBench Runner")
    print(f"{'-' * 60}")
    print(f"  Prompt : {args.prompt}")
    print(f"  Models : {args.models}")
    print(f"  Runs   : {args.runs} per model")

    try:
        prompt_text = load_prompt(args.prompt)
    except FileNotFoundError as e:
        sys.exit(str(e))

    try:
        drawings_pdf, specs_pdf = load_pdfs()
    except (EnvironmentError, FileNotFoundError) as e:
        sys.exit(str(e))

    drawings_name = (
        Path(os.environ.get("DRAWING_SET_DRAWINGS_PATH", "")).name or None
    )
    specs_name = (
        Path(os.environ.get("DRAWING_SET_SPECS_PATH", "")).name or None
    )

    run_ts = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H-%M")
    run_dir = OUTPUTS_DIR / run_ts
    run_dir.mkdir(parents=True, exist_ok=True)
    print(f"  Output : {run_dir}\n")

    all_results: list[RunResult] = []
    top_level_errors: list[str] = []

    for model_name in args.models:
        print(f"[{model_name}]")
        try:
            adapter = build_adapter(model_name)
        except Exception as e:
            print(f"  ERROR building adapter: {e}")
            top_level_errors.append(f"{model_name}: {e}")
            continue

        for run_num in range(1, args.runs + 1):
            print(f"  run {run_num}/{args.runs} — calling API...", end="", flush=True)
            result = adapter.run(
                prompt=prompt_text,
                drawings_pdf=drawings_pdf,
                specs_pdf=specs_pdf,
                run_number=run_num,
                prompt_file=args.prompt,
            )
            all_results.append(result)

            if result.error:
                print(f" FAILED ({result.latency_seconds}s)")
                print(f"    Error: {result.error}")
                top_level_errors.append(f"{model_name} run {run_num}: {result.error}")
                save_run_outputs(result, run_dir)
            else:
                think_str = (
                    f" | {result.thinking_tokens} think tok"
                    if result.thinking_tokens
                    else ""
                )
                print(
                    f" OK ({result.latency_seconds}s | "
                    f"in:{result.input_tokens} out:{result.output_tokens}"
                    f"{think_str})"
                )
                txt_p, json_p = save_run_outputs(result, run_dir)
                print(f"    -> {txt_p.name}, {json_p.name}")

    manifest_path = write_manifest(
        all_results,
        run_dir,
        args.prompt,
        drawings_name,
        specs_name,
        top_level_errors,
    )

    successful = sum(1 for r in all_results if not r.error)
    print(f"\n{'-' * 60}")
    print(f"Done. {successful}/{len(all_results)} runs succeeded.")
    print(f"Manifest : {manifest_path}")
    if top_level_errors:
        print(f"Errors   : {len(top_level_errors)} (see manifest.json)")
    print(f"{'-' * 60}\n")


if __name__ == "__main__":
    main()
