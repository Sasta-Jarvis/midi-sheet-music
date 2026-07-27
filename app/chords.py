from fractions import Fraction

from app.models import ChordEvent, NoteEvent, ReadabilitySetting

THRESHOLDS = {
    "literal": Fraction(0),
    "balanced": Fraction(1, 16),
    "aggressive": Fraction(1, 8),
}


def detect_chords(
    notes: list[NoteEvent], readability: ReadabilitySetting
) -> list[ChordEvent]:
    if not notes:
        return []
    threshold = THRESHOLDS[readability]
    groups: list[list[NoteEvent]] = []
    for note in sorted(notes, key=lambda item: (item.start, item.pitch)):
        if not groups or note.start - groups[-1][0].start > threshold:
            groups.append([note])
        else:
            groups[-1].append(note)

    events: list[ChordEvent] = []
    for group in groups:
        start = min(note.start for note in group)
        durations = sorted(note.duration for note in group)
        duration = durations[len(durations) // 2] if readability == "aggressive" else max(durations)
        events.append(
            ChordEvent(
                pitches=tuple(sorted({note.pitch for note in group})),
                start=start,
                duration=duration,
            )
        )
    return events

