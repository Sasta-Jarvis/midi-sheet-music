from fractions import Fraction

from app.models import NoteEvent
from app.quantization import quantize_notes, round_to_grid


def test_rounds_timing_noise_to_sixteenth_grid() -> None:
    assert round_to_grid(Fraction(49, 100), Fraction(1, 4)) == Fraction(1, 2)


def test_quantizes_start_and_duration() -> None:
    note = NoteEvent(60, Fraction(49, 100), Fraction(51, 100), 90)
    result = quantize_notes([note], "sixteenth", "balanced")[0]
    assert result.start == Fraction(1, 2)
    assert result.duration == Fraction(1, 2)


def test_balanced_mode_prevents_tiny_notes() -> None:
    note = NoteEvent(60, Fraction(0), Fraction(1, 100), 90)
    assert quantize_notes([note], "eighth", "balanced")[0].duration == Fraction(1, 2)

