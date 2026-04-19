from __future__ import annotations

from pathlib import Path
from typing import List, Dict
import re


def read_text_file(path: str | Path) -> str:
    return Path(path).read_text(encoding="utf-8", errors="ignore")


def parse_srt(srt_text: str) -> List[Dict]:
    blocks = re.split(r"\n\s*\n", srt_text.strip())
    segments = []

    pattern = re.compile(
        r"(?P<idx>\d+)\s+"
        r"(?P<start>\d{2}:\d{2}:\d{2},\d{3})\s-->\s(?P<end>\d{2}:\d{2}:\d{2},\d{3})\s+"
        r"(?P<text>[\s\S]+)",
        re.MULTILINE,
    )

    for block in blocks:
        block = block.strip()
        match = pattern.match(block)
        if not match:
            continue
        text = match.group("text").strip().replace("\r", "")
        segments.append(
            {
                "id": int(match.group("idx")),
                "start": match.group("start"),
                "end": match.group("end"),
                "text": text,
            }
        )

    return segments


def transcript_to_pseudo_srt(text: str, max_words: int = 10) -> List[Dict]:
    text = re.sub(r"\s+", " ", text.strip())
    if not text:
        return []

    words = text.split()
    chunks = [words[i:i + max_words] for i in range(0, len(words), max_words)]
    segments = []

    for i, chunk in enumerate(chunks, start=1):
        start_seconds = (i - 1) * 3
        end_seconds = i * 3
        segments.append(
            {
                "id": i,
                "start": seconds_to_srt(start_seconds),
                "end": seconds_to_srt(end_seconds),
                "text": " ".join(chunk),
            }
        )

    return segments


def seconds_to_srt(seconds: float) -> str:
    total_ms = int(round(seconds * 1000))
    hours = total_ms // 3_600_000
    total_ms %= 3_600_000
    minutes = total_ms // 60_000
    total_ms %= 60_000
    secs = total_ms // 1000
    millis = total_ms % 1000
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def build_srt(segments: List[Dict]) -> str:
    blocks = []
    for i, seg in enumerate(segments, start=1):
        blocks.append(
            f"{i}\n{seg['start']} --> {seg['end']}\n{seg['text'].strip()}"
        )
    return "\n\n".join(blocks) + "\n"


def save_output_file(content: str, path: str | Path) -> str:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")
    return str(output_path)
