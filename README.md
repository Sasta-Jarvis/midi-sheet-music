# MIDI Sheet Music

A deliberately small piano MIDI-to-notation service. It reads MIDI timing,
quantizes starts and durations, groups near-simultaneous notes into chords,
produces MusicXML with `music21`, engraves vector PDF pages with embedded
Verovio and CairoSVG libraries, and previews the result with
OpenSheetMusicDisplay. No desktop notation application is used by the service.

Everything runs server-side; the only client dependency is a modern browser.

## Run locally

```bash
python -m venv .venv
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Open `http://localhost:8000`.

## Scope

The MVP supports completed piano note events, one notated voice, MIDI/manual
tempo, auto/manual time signature, four quantization grids, and three
deterministic cleanup strengths. It intentionally does not infer hands,
dynamics, pedal, fingerings, or multiple voices.

## Development deployment

Deployment is orchestrated from the private `Sasta-Jarvis/home-cluster`
repository so its repository-scoped runner is never exposed to application
pull requests. It builds an exact commit from this repository and deploys it to
the `midi-sheet-music-dev` namespace. The application is exposed only on the
cluster's Tailscale address at NodePort `30220`.
