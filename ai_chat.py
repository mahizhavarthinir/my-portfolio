"""Modular AI chat engine for 'Ask Mahi's AI' portfolio assistant.

Loads strictly verified facts from knowledge_base.json (zero private info)
with keyword/intent matching and an optional Gemini/LLM provider hook.
"""

from __future__ import annotations

import json
import os
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from validators import sanitize_text

KNOWLEDGE_PATH = Path(__file__).resolve().parent / "knowledge_base.json"
TOKEN_RE = re.compile(r"[a-z0-9.+]+")


@lru_cache(maxsize=1)
def load_knowledge_base() -> dict[str, Any]:
    """Load and cache the verified JSON portfolio knowledge base."""
    with KNOWLEDGE_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _keyword_match_reply(question: str, kb: dict[str, Any]) -> tuple[str, str]:
    """Score intents in knowledge_base.json against the visitor's question."""
    lowered = question.lower()
    tokens = set(TOKEN_RE.findall(lowered))

    best_intent = None
    best_score = 0

    for intent in kb.get("intents", []):
        score = 0
        for kw in intent.get("keywords", []):
            kw_low = kw.lower()
            if " " in kw_low:
                if kw_low in lowered:
                    score += 3
            elif kw_low in tokens or kw_low in lowered:
                score += 2 if kw_low in tokens else 1

        if score > best_score:
            best_score = score
            best_intent = intent

    if best_intent and best_score > 0:
        return best_intent["reply"], best_intent["id"]

    return kb.get("fallback", "I can tell you about my projects, skills, education or research."), "fallback"


def _external_llm_reply(question: str, kb: dict[str, Any]) -> str | None:
    """Optional extension point for external LLM providers (e.g., Gemini API).

    Configure LLM_PROVIDER=gemini and LLM_API_KEY in .env to wire in an LLM
    while keeping the local JSON knowledge base as a reliable fallback.
    """
    provider = os.environ.get("LLM_PROVIDER", "").strip().lower()
    api_key = os.environ.get("LLM_API_KEY", "").strip()
    if not provider or not api_key:
        return None
    return None


def generate_ai_reply(raw_message: str) -> dict[str, Any]:
    """Sanitize visitor query and return an assistant response."""
    cleaned = sanitize_text(raw_message)
    if not cleaned:
        return {
            "success": False,
            "reply": "Please enter a question so I can help.",
            "intent": "empty",
            "source": "validation",
        }

    if len(cleaned) > 500:
        cleaned = cleaned[:500]

    kb = load_knowledge_base()

    llm_answer = _external_llm_reply(cleaned, kb)
    if llm_answer:
        return {
            "success": True,
            "reply": llm_answer,
            "intent": "llm",
            "source": "llm",
        }

    reply_text, intent_id = _keyword_match_reply(cleaned, kb)
    return {
        "success": True,
        "reply": reply_text,
        "intent": intent_id,
        "source": "knowledge_base",
    }
