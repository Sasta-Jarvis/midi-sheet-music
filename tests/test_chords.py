from fractions import Fraction

from app.chords import detect_chords
from app.models import NoteEvent


def test_balanced_groups_near_simultaneous_notes() -> None:
    notes = [
        NoteEvent(60, Fraction(0), Fraction(1), 80),
        NoteEvent(64, Fraction(1, 32), Fraction(1), 80),
        NoteEvent(67, Fraction(1, 16), Fraction(1), 80),
    ]
    result = detect_chords(notes, "balanced")
    assert len(result) == 1
    assert result[0].pitches == (60, 64, 67)


def test_literal_keeps_distinct_starts_separate() -> None:
    notes = [
        NoteEvent(60, Fraction(0), Fraction(1), 80),
        NoteEvent(64, Fraction(1, 32), Fraction(1), 80),
    ]
    assert len(detect_chords(notes, "literal")) == 2


def test_duplicate_pitches_are_removed_from_chord() -> None:
    notes = [
        NoteEvent(60, Fraction(0), Fraction(1), 80),
        NoteEvent(60, Fraction(0), Fraction(1), 90),
    ]
    assert detect_chords(notes, "balanced")[0].pitches == (60,)

