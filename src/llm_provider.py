"""Groq LLM provider for ADiLE.

Runtime-only key read: st.secrets["GROQ_API_KEY"] or os.environ.
Never prints or logs the key. Returns (None, "none") on any failure so the
deterministic TF-IDF + pandas path remains the source of truth.
"""
from __future__ import annotations

import json
import os
import re
from typing import Any


def get_groq_key() -> str | None:
    try:
        import streamlit as st  # type: ignore
        secrets = getattr(st, "secrets", None)
        if secrets is not None:
            v = secrets.get("GROQ_API_KEY")
            if v:
                return v
    except Exception:
        pass
    return os.environ.get("GROQ_API_KEY")


def provider() -> dict[str, Any]:
    return {"name": "groq", "available": bool(get_groq_key())}


def _clean_json(raw: str) -> str:
    return re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()


def ask_json(prompt: str, schema_hint: str, timeout_s: float = 8.0
             ) -> tuple[dict[str, Any] | None, str]:
    key = get_groq_key()
    if not key:
        return None, "none"
    try:
        from groq import Groq
    except Exception:
        return None, "none"
    client = Groq(api_key=key, timeout=timeout_s)
    for model in ("openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"):
        try:
            resp = client.chat.completions.create(
                model=model,
                temperature=0.0,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": schema_hint},
                    {"role": "user", "content": prompt},
                ],
            )
            raw = resp.choices[0].message.content or ""
            data = json.loads(_clean_json(raw))
            if isinstance(data, dict) and "intent" in data and "filters" in data:
                return data, "groq"
        except Exception:
            continue
    return None, "none"


def ask_text(prompt: str, system_prompt: str | None = None,
             timeout_s: float = 10.0) -> tuple[str | None, str]:
    key = get_groq_key()
    if not key:
        return None, "none"
    try:
        from groq import Groq
    except Exception:
        return None, "none"
    client = Groq(api_key=key, timeout=timeout_s)
    msgs: list[dict[str, str]] = []
    if system_prompt:
        msgs.append({"role": "system", "content": system_prompt})
    msgs.append({"role": "user", "content": prompt})
    try:
        resp = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            temperature=0.0,
            messages=msgs,
        )
        text = (resp.choices[0].message.content or "").strip()
        return (text, "groq") if text else (None, "none")
    except Exception:
        return None, "none"
