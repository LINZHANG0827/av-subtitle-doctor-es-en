from av_subtitle_doctor.io_utils import parse_srt, build_srt, transcript_to_pseudo_srt
from av_subtitle_doctor.subtitle_logic import detect_issues, heuristic_rewrite_text


def test_parse_srt_roundtrip():
    raw = """1
00:00:00,000 --> 00:00:01,000
hello there

2
00:00:01,000 --> 00:00:02,000
general kenobi
"""
    segments = parse_srt(raw)
    rebuilt = build_srt(segments)
    assert "hello there" in rebuilt
    assert len(segments) == 2


def test_detect_issues_flags_long_line():
    text = "this is a very long subtitle line that should definitely trigger a readability warning for timing"
    issues = detect_issues(text)
    assert any("too long" in issue.lower() for issue in issues)


def test_transcript_to_pseudo_srt_generates_segments():
    segments = transcript_to_pseudo_srt("one two three four five six seven eight nine ten eleven")
    assert len(segments) >= 2


def test_heuristic_rewrite_returns_text():
    output = heuristic_rewrite_text("hola, vale", "Spanish", "English", "natural")
    assert isinstance(output, str)
    assert output
