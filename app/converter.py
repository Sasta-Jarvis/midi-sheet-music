from pathlib import Path

from app.chords import detect_chords
from app.midi_parser import parse_midi
from app.models import ConversionSettings
from app.musicxml import generate_musicxml
from app.pdf_renderer import render_pdf
from app.quantization import quantize_notes


def convert_midi(
    midi_path: Path,
    musicxml_path: Path,
    pdf_path: Path,
    settings: ConversionSettings,
) -> tuple[float, str]:
    parsed = parse_midi(midi_path)
    bpm = (
        float(settings.manual_bpm)
        if settings.tempo_mode == "manual" and settings.manual_bpm
        else parsed.tempo_bpm
    )
    signature = (
        parsed.time_signature
        if settings.time_signature == "auto"
        else settings.time_signature
    )
    quantized = quantize_notes(parsed.notes, settings.quantization, settings.readability)
    events = detect_chords(quantized, settings.readability)
    generate_musicxml(events, musicxml_path, bpm, signature, midi_path.stem)
    render_pdf(musicxml_path, pdf_path)
    return bpm, signature
