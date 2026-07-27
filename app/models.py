from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

TempoMode = Literal["midi", "manual"]
TimeSignatureSetting = Literal["auto", "4/4", "3/4", "6/8"]
QuantizationSetting = Literal["quarter", "eighth", "sixteenth", "triplets"]
ReadabilitySetting = Literal["literal", "balanced", "aggressive"]


@dataclass(frozen=True, slots=True)
class NoteEvent:
    pitch: int
    start: Fraction
    duration: Fraction
    velocity: int


@dataclass(frozen=True, slots=True)
class ParsedMidi:
    notes: list[NoteEvent]
    tempo_bpm: float
    time_signature: str


@dataclass(frozen=True, slots=True)
class ChordEvent:
    pitches: tuple[int, ...]
    start: Fraction
    duration: Fraction


@dataclass(frozen=True, slots=True)
class ConversionSettings:
    tempo_mode: TempoMode = "midi"
    manual_bpm: int | None = None
    time_signature: TimeSignatureSetting = "auto"
    quantization: QuantizationSetting = "sixteenth"
    readability: ReadabilitySetting = "balanced"

