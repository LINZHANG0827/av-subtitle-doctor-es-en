from __future__ import annotations

import tempfile
from pathlib import Path
from typing import List, Dict

import gradio as gr
import pandas as pd

from av_subtitle_doctor.io_utils import (
    read_text_file,
    parse_srt,
    transcript_to_pseudo_srt,
    build_srt,
    save_output_file,
)
from av_subtitle_doctor.subtitle_logic import (
    build_issue_rows,
    summarize_issue_counts,
    assemble_summary_markdown,
    heuristic_rewrite_text,
    normalize_transcription_segments,
)
from av_subtitle_doctor.openai_client import ai_rewrite_srt, diarized_transcription, get_client


def load_input_segments(srt_file, transcript_text: str) -> List[Dict]:
    if srt_file:
        srt_text = read_text_file(srt_file)
        segments = parse_srt(srt_text)
        if segments:
            return segments

    if transcript_text and transcript_text.strip():
        return transcript_to_pseudo_srt(transcript_text)

    return []


def run_subtitle_doctor(
    srt_file,
    transcript_text,
    source_language,
    target_language,
    style,
    context_notes,
):
    segments = load_input_segments(srt_file, transcript_text)
    if not segments:
        raise gr.Error("Upload an SRT file or paste a transcript first.")

    original_srt = build_srt(segments)
    mode = "Demo mode"

    try:
        if get_client() is not None:
            result = ai_rewrite_srt(
                srt_text=original_srt,
                source_language=source_language,
                target_language=target_language,
                style=style,
                context_notes=context_notes or "",
            )
            revised_segments = []
            for item in result.get("segments", []):
                revised_segments.append(
                    {
                        "id": item["id"],
                        "start": item["start"],
                        "end": item["end"],
                        "text": item["rewritten"],
                    }
                )
            if revised_segments:
                mode = "OpenAI-assisted rewrite"
            else:
                raise ValueError("AI returned no segments.")
        else:
            raise RuntimeError("No API key configured.")
    except Exception:
        revised_segments = []
        for seg in segments:
            revised_segments.append(
                {
                    "id": seg["id"],
                    "start": seg["start"],
                    "end": seg["end"],
                    "text": heuristic_rewrite_text(
                        seg["text"],
                        source_language=source_language,
                        target_language=target_language,
                        style=style,
                    ),
                }
            )

    issue_rows = build_issue_rows(segments)
    issue_summary = summarize_issue_counts(segments)
    summary_md = assemble_summary_markdown(
        issue_summary=issue_summary,
        source_language=source_language,
        target_language=target_language,
        style=style,
        mode=mode,
    )

    revised_srt = build_srt(revised_segments)
    temp_dir = Path(tempfile.mkdtemp())
    output_path = save_output_file(revised_srt, temp_dir / "revised_subtitles.srt")

    return (
        summary_md,
        pd.DataFrame(issue_rows),
        original_srt,
        revised_srt,
        output_path,
    )


def transcribe_audio(audio_file):
    if not audio_file:
        raise gr.Error("Upload an audio file first.")

    if get_client() is None:
        raise gr.Error("Add OPENAI_API_KEY in a .env file to enable speaker-aware transcription.")

    result = diarized_transcription(audio_file)
    segments = normalize_transcription_segments(result.get("segments", []))
    srt_text = build_srt(segments)

    rows = []
    for seg in segments:
        rows.append(
            {
                "Segment": seg["id"],
                "Speaker": seg.get("speaker", ""),
                "Start": seg["start"],
                "End": seg["end"],
                "Text": seg["text"],
            }
        )

    temp_dir = Path(tempfile.mkdtemp())
    output_path = save_output_file(srt_text, temp_dir / "transcribed_segments.srt")

    return pd.DataFrame(rows), srt_text, output_path


with gr.Blocks(title="AV Subtitle Doctor (ES ↔ EN)") as demo:
    gr.Markdown(
        """
# AV Subtitle Doctor (ES ↔ EN)

A portfolio-grade demo for **subtitle QA, bilingual rewriting, and optional speaker-aware transcription**.

This app is built to showcase:
- subtitle-specific quality control
- Spanish ↔ English localization
- noisy transcript handling
- practical NLP for audiovisual language workflows
"""
    )

    with gr.Tab("Subtitle QA + Rewrite"):
        with gr.Row():
            srt_file = gr.File(label="Upload SRT file", file_types=[".srt"])
            transcript_text = gr.Textbox(
                label="Or paste transcript text",
                lines=10,
                placeholder="Paste Spanish or English transcript here if you do not have an SRT file.",
            )

        with gr.Row():
            source_language = gr.Dropdown(
                choices=["Spanish", "English"],
                value="Spanish",
                label="Source language",
            )
            target_language = gr.Dropdown(
                choices=["English", "Spanish"],
                value="English",
                label="Target language",
            )
            style = gr.Dropdown(
                choices=[
                    ("Natural subtitle", "natural"),
                    ("Dubbing-friendly", "dubbing"),
                    ("Concise platform style", "platform"),
                ],
                value="natural",
                label="Output style",
            )

        context_notes = gr.Textbox(
            label="Optional context notes",
            lines=3,
            placeholder="Example: social video, interview, documentary, conversational tone, youth audience...",
        )

        run_btn = gr.Button("Run subtitle QA + rewrite", variant="primary")

        summary_md = gr.Markdown()
        issue_df = gr.Dataframe(label="Issue diagnosis", interactive=False)
        original_srt = gr.Textbox(label="Original subtitle material", lines=12)
        revised_srt = gr.Textbox(label="Revised subtitle output", lines=12)
        revised_download = gr.File(label="Download revised SRT")

        run_btn.click(
            fn=run_subtitle_doctor,
            inputs=[srt_file, transcript_text, source_language, target_language, style, context_notes],
            outputs=[summary_md, issue_df, original_srt, revised_srt, revised_download],
        )

    with gr.Tab("Speaker-aware transcription (optional)"):
        gr.Markdown(
            """
Upload an **audio file** to create a diarized transcript and subtitle-style output.

This tab requires `OPENAI_API_KEY` because it calls the OpenAI audio transcription endpoint.
"""
        )
        audio_file = gr.File(label="Upload audio file", file_types=[".wav", ".mp3", ".m4a", ".ogg", ".flac", ".webm", ".mp4"])
        transcribe_btn = gr.Button("Transcribe with speaker labels")
        transcript_df = gr.Dataframe(label="Speaker-aware transcript", interactive=False)
        transcript_srt = gr.Textbox(label="Generated subtitle-style SRT", lines=16)
        transcript_download = gr.File(label="Download diarized SRT")

        transcribe_btn.click(
            fn=transcribe_audio,
            inputs=[audio_file],
            outputs=[transcript_df, transcript_srt, transcript_download],
        )

    with gr.Accordion("Included example files", open=False):
        gr.Markdown(
            """
Use the files in the `examples/` folder to make the repo feel complete:
- `input_spanish_sample.srt`
- `output_english_sample.srt`
- `input_english_sample.srt`
- `output_spanish_sample.srt`
- `sample_transcript.txt`
"""
        )

if __name__ == "__main__":
    demo.launch()
