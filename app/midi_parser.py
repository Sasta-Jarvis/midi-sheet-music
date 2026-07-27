from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import mido

from app.models import NoteEvent, ParsedMidi


def parse_midi(path: Path) -> ParsedMidi:
    midi = mido.MidiFile(path)
    tempo = 500_000
    signature = "4/4"
    absolute = 0
    active: dict[tuple[int, int], list[tuple[int, int]]] = defaultdict(list)
    notes: list[NoteEvent] = []

    for message in mido.merge_tracks(midi.tracks):
        absolute += message.time
        if message.type == "set_tempo" and tempo == 500_000:
            tempo = message.tempo
        elif message.type == "time_signature":
            signature = f"{message.numerator}/{message.denominator}"
        elif message.type == "note_on" and message.velocity > 0:
            active[(message.channel, message.note)].append((absolute, message.velocity))
        elif message.type in {"note_off", "note_on"}:
            key = (message.channel, message.note)
            if active[key]:
                start, velocity = active[key].pop(0)
                ticks = max(1, absolute - start)
                notes.append(
                    NoteEvent(
                        pitch=message.note,
                        start=Fraction(start, midi.ticks_per_beat),
                        duration=Fraction(ticks, midi.ticks_per_beat),
                        velocity=velocity,
                    )
                )

    if not notes:
        raise ValueError("The MIDI file contains no completed notes.")
    return ParsedMidi(
        notes=sorted(notes, key=lambda note: (note.start, note.pitch)),
        tempo_bpm=mido.tempo2bpm(tempo),
        time_signature=signature,
    )

