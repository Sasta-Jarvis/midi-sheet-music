from fractions import Fraction

from app.models import NoteEvent, QuantizationSetting, ReadabilitySetting

GRID = {
    "quarter": Fraction(1),
    "eighth": Fraction(1, 2),
    "sixteenth": Fraction(1, 4),
    "triplets": Fraction(1, 3),
}


def round_to_grid(value: Fraction, grid: Fraction) -> Fraction:
    units = value / grid
    rounded = (units.numerator * 2 + units.denominator) // (2 * units.denominator)
    return rounded * grid


def quantize_notes(
    notes: list[NoteEvent],
    setting: QuantizationSetting,
    readability: ReadabilitySetting,
) -> list[NoteEvent]:
    grid = GRID[setting]
    minimum = grid if readability != "literal" else grid / 2
    output: list[NoteEvent] = []
    for note in notes:
        start = round_to_grid(note.start, grid)
        duration = max(minimum, round_to_grid(note.duration, grid))
        output.append(
            NoteEvent(
                pitch=note.pitch,
                start=start,
                duration=duration,
                velocity=note.velocity,
            )
        )
    return sorted(output, key=lambda note: (note.start, note.pitch))

