from fractions import Fraction
from pathlib import Path

from music21 import chord, clef, instrument, metadata, meter, note, stream, tempo

from app.models import ChordEvent


def _quarter_length(value: Fraction) -> float:
    return value.numerator / value.denominator


def generate_musicxml(
    events: list[ChordEvent],
    output: Path,
    bpm: float,
    time_signature: str,
    title: str,
) -> None:
    score = stream.Score()
    score.metadata = metadata.Metadata(title=title, composer="MIDI Sheet Music")
    part = stream.Part()
    part.insert(0, instrument.Piano())
    part.insert(0, meter.TimeSignature(time_signature))
    part.insert(0, tempo.MetronomeMark(number=bpm))
    average_pitch = sum(sum(event.pitches) for event in events) / sum(
        len(event.pitches) for event in events
    )
    part.insert(0, clef.BassClef() if average_pitch < 60 else clef.TrebleClef())

    cursor = Fraction(0)
    for event in events:
        if event.start > cursor:
            rest = note.Rest(quarterLength=_quarter_length(event.start - cursor))
            part.append(rest)
        element = (
            note.Note(event.pitches[0])
            if len(event.pitches) == 1
            else chord.Chord(event.pitches)
        )
        element.quarterLength = _quarter_length(event.duration)
        part.append(element)
        cursor = max(cursor, event.start + event.duration)
    score.insert(0, part)
    score.makeMeasures(inPlace=True)
    score.write("musicxml", fp=output)
