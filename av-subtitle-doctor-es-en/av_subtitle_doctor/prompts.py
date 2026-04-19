def rewrite_prompt(source_language: str, target_language: str, style: str, context_notes: str, srt_text: str) -> str:
    return f"""
You are a subtitle QA and bilingual localization specialist.

Task:
1. Review the subtitle material below.
2. Diagnose readability, timing, register, and direct-translation issues.
3. Rewrite each segment in {target_language}.
4. Preserve segment order and timestamps.
5. Keep lines subtitle-friendly and natural for audiovisual use.
6. Style target: {style}.
7. Context notes: {context_notes or "None provided"}.

Return ONLY valid JSON with this shape:
{{
  "segments": [
    {{
      "id": 1,
      "start": "00:00:00,000",
      "end": "00:00:02,500",
      "original": "original text",
      "rewritten": "rewritten subtitle line",
      "issues": ["issue 1", "issue 2"]
    }}
  ]
}}

Source language: {source_language}
Target language: {target_language}

Subtitle material:
{srt_text}
""".strip()
