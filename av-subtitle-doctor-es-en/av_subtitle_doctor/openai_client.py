from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Dict, Any, List, Optional

from dotenv import load_dotenv

try:
    from openai import OpenAI
except Exception:  # pragma: no cover
    OpenAI = None  # type: ignore

from .prompts import rewrite_prompt


load_dotenv()


def get_client() -> Optional["OpenAI"]:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key or OpenAI is None:
        return None
    return OpenAI(api_key=api_key)


def ai_rewrite_srt(
    srt_text: str,
    source_language: str,
    target_language: str,
    style: str,
    context_notes: str,
) -> Dict[str, Any]:
    client = get_client()
    if client is None:
        raise RuntimeError("OPENAI_API_KEY not configured.")

    model = os.getenv("OPENAI_TEXT_MODEL", "gpt-4.1-mini")
    prompt = rewrite_prompt(source_language, target_language, style, context_notes, srt_text)

    response = client.responses.create(
        model=model,
        input=prompt,
        text={"format": {"type": "text"}},
    )

    text = getattr(response, "output_text", None)
    if not text:
        # conservative fallback
        text = response.output[0].content[0].text  # type: ignore[attr-defined]

    return json.loads(text)


def diarized_transcription(audio_path: str | Path) -> Dict[str, Any]:
    client = get_client()
    if client is None:
        raise RuntimeError("OPENAI_API_KEY not configured.")

    model = os.getenv("OPENAI_TRANSCRIBE_MODEL", "gpt-4o-transcribe-diarize")
    with open(audio_path, "rb") as audio_file:
        result = client.audio.transcriptions.create(
            model=model,
            file=audio_file,
            response_format="diarized_json",
        )

    if isinstance(result, dict):
        return result
    return result.model_dump()
