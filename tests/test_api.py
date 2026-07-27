from pathlib import Path

import mido
from fastapi.testclient import TestClient

from app.main import app


def make_midi(path: Path) -> None:
    midi = mido.MidiFile(ticks_per_beat=480)
    track = mido.MidiTrack()
    track.append(mido.MetaMessage("time_signature", numerator=4, denominator=4))
    track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(120)))
    track.append(mido.Message("note_on", note=60, velocity=90, time=0))
    track.append(mido.Message("note_off", note=60, velocity=0, time=480))
    midi.tracks.append(track)
    midi.save(path)


def test_health() -> None:
    assert TestClient(app).get("/health").json() == {"status": "ok"}


def test_conversion_returns_downloadable_musicxml(
    tmp_path: Path, monkeypatch
) -> None:
    midi_path = tmp_path / "scale.mid"
    make_midi(midi_path)

    def fake_pdf(_musicxml: Path, output: Path) -> None:
        output.write_bytes(b"%PDF-1.4 test")

    monkeypatch.setattr("app.converter.render_pdf", fake_pdf)
    with midi_path.open("rb") as source:
        response = TestClient(app).post(
            "/api/convert",
            files={"midi_file": ("scale.mid", source, "audio/midi")},
            data={"quantization": "sixteenth", "readability": "balanced"},
        )

    assert response.status_code == 200
    musicxml = TestClient(app).get(response.json()["musicxml_url"])
    assert musicxml.status_code == 200
    assert b"score-partwise" in musicxml.content
