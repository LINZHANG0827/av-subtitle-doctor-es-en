from __future__ import annotations

from typing import List, Dict, Tuple
import re
import html


STYLE_LABELS = {
    "natural": "Natural subtitle",
    "dubbing": "Dubbing-friendly",
    "platform": "Concise platform style",
}


def detect_issues(text: str) -> List[str]:
    issues: List[str] = []
    clean = text.strip()

    if len(clean) > 42:
        issues.append("Line may be too long for subtitle readability.")
    if clean.count("...") > 0:
        issues.append("Ellipsis may feel heavy or unnatural.")
    if "  " in clean:
        issues.append("Contains double spaces.")
    if clean and clean[0].islower():
        issues.append("Starts with lowercase; may need normalization.")
    if re.search(r"[!?]{2,}", clean):
        issues.append("Repeated punctuation may be too strong for subtitles.")
    if re.search(r"\b(uh|um|eh)\b", clean, flags=re.IGNORECASE):
        issues.append("Filled pauses may need selective cleanup.")
    if re.search(r"\bactually\b|\bliterally\b|\bbasically\b", clean, flags=re.IGNORECASE):
        issues.append("Possible filler / discourse marker.")
    if re.search(r"\bi am going to\b", clean, flags=re.IGNORECASE):
        issues.append("Could be shortened for subtitle timing.")
    if re.search(r"\bestoy\b.*\bcomo\b", clean, flags=re.IGNORECASE):
        issues.append("Possible direct-translation phrasing from Spanish.")
    if clean.endswith(","):
        issues.append("Trailing comma feels incomplete.")
    if "\n" in clean and any(len(line) > 42 for line in clean.splitlines()):
        issues.append("At least one subtitle row is too long.")

    return issues


def summarize_issue_counts(segments: List[Dict]) -> Dict[str, int]:
    long_lines = 0
    punctuation = 0
    filler = 0
    lower = 0

    for seg in segments:
        text = seg["text"]
        issues = detect_issues(text)
        if any("too long" in issue.lower() for issue in issues):
            long_lines += 1
        if any("punctuation" in issue.lower() or "ellipsis" in issue.lower() for issue in issues):
            punctuation += 1
        if any("filler" in issue.lower() or "filled pauses" in issue.lower() for issue in issues):
            filler += 1
        if any("lowercase" in issue.lower() for issue in issues):
            lower += 1

    return {
        "segments": len(segments),
        "long_lines": long_lines,
        "punctuation_issues": punctuation,
        "filler_or_discourse_markers": filler,
        "normalization_flags": lower,
    }


def heuristic_rewrite_text(text: str, source_language: str, target_language: str, style: str) -> str:
    clean = html.unescape(text.strip())
    clean = re.sub(r"\s+", " ", clean)
    clean = clean.replace(" ,", ",").replace(" .", ".").replace(" !", "!").replace(" ?", "?")
    clean = re.sub(r"[!?]{2,}", "!", clean)
    clean = clean.replace("...", "…")

    if style == "dubbing":
        clean = clean.replace("do not", "don't").replace("cannot", "can't").replace("I am", "I'm")
    elif style == "platform":
        clean = re.sub(r"\bactually\b|\bliterally\b|\bbasically\b", "", clean, flags=re.IGNORECASE)
        clean = re.sub(r"\s+", " ", clean).strip()

    if source_language == "Spanish" and target_language == "English":
        mapping = {
            "hola": "hi",
            "vale": "okay",
            "gracias": "thanks",
            "sí": "yes",
            "no pasa nada": "it's okay",
            "vamos": "let's go",
            "¿": "",
            "¡": "",
        }
        lowered = clean.lower()
        for src, tgt in mapping.items():
            lowered = lowered.replace(src, tgt)
        clean = lowered.capitalize()
    elif source_language == "English" and target_language == "Spanish":
        mapping = {
            "hi": "hola",
            "okay": "vale",
            "thanks": "gracias",
            "let's go": "vamos",
            "it's okay": "no pasa nada",
        }
        lowered = clean.lower()
        for src, tgt in mapping.items():
            lowered = lowered.replace(src, tgt)
        clean = lowered.capitalize()

    if clean and clean[0].islower():
        clean = clean[0].upper() + clean[1:]

    return clean


def build_issue_rows(segments: List[Dict]) -> List[Dict]:
    rows = []
    for seg in segments:
        issues = detect_issues(seg["text"])
        rows.append(
            {
                "Segment": seg["id"],
                "Original": seg["text"],
                "Issues": " | ".join(issues) if issues else "No major issue detected.",
            }
        )
    return rows


def assemble_summary_markdown(
    issue_summary: Dict[str, int],
    source_language: str,
    target_language: str,
    style: str,
    mode: str,
) -> str:
    return f"""## AV Subtitle Doctor summary

**Direction:** {source_language} → {target_language}  
**Mode:** {mode}  
**Style:** {STYLE_LABELS.get(style, style)}

- Segments reviewed: **{issue_summary['segments']}**
- Long-line flags: **{issue_summary['long_lines']}**
- Punctuation / ellipsis flags: **{issue_summary['punctuation_issues']}**
- Filler / discourse-marker flags: **{issue_summary['filler_or_discourse_markers']}**
- Normalization flags: **{issue_summary['normalization_flags']}**

This summary is meant to resemble a practical subtitle QA pass rather than a generic translation output.
"""


def normalize_transcription_segments(segments: List[Dict]) -> List[Dict]:
    normalized = []
    for i, seg in enumerate(segments, start=1):
        start = seg.get("start", 0.0)
        end = seg.get("end", start + 3.0)
        normalized.append(
            {
                "id": i,
                "start": seconds_to_srt(start),
                "end": seconds_to_srt(end),
                "text": seg.get("text", "").strip(),
                "speaker": seg.get("speaker", ""),
            }
        )
    return normalized


def seconds_to_srt(seconds: float) -> str:
    total_ms = int(round(seconds * 1000))
    hours = total_ms // 3_600_000
    total_ms %= 3_600_000
    minutes = total_ms // 60_000
    total_ms %= 60_000
    secs = total_ms // 1000
    millis = total_ms % 1000
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
