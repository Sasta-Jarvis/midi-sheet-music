import shutil
import uuid
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.converter import convert_midi
from app.models import ConversionSettings

BASE_DIR = Path(__file__).resolve().parent.parent
ARTIFACT_DIR = Path("/tmp/midi-sheet-music")
ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="MIDI Sheet Music", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/convert")
async def convert(
    midi_file: UploadFile = File(...),
    tempo_mode: str = Form("midi"),
    manual_bpm: int | None = Form(None),
    time_signature: str = Form("auto"),
    quantization: str = Form("sixteenth"),
    readability: str = Form("balanced"),
) -> JSONResponse:
    if not midi_file.filename or Path(midi_file.filename).suffix.lower() not in {".mid", ".midi"}:
        raise HTTPException(400, "Please upload a .mid or .midi file.")
    if tempo_mode == "manual" and (manual_bpm is None or not 20 <= manual_bpm <= 300):
        raise HTTPException(422, "Manual tempo must be between 20 and 300 BPM.")
    try:
        settings = ConversionSettings(
            tempo_mode=tempo_mode,  # type: ignore[arg-type]
            manual_bpm=manual_bpm,
            time_signature=time_signature,  # type: ignore[arg-type]
            quantization=quantization,  # type: ignore[arg-type]
            readability=readability,  # type: ignore[arg-type]
        )
        job_id = uuid.uuid4().hex
        job_dir = ARTIFACT_DIR / job_id
        job_dir.mkdir()
        midi_path = job_dir / Path(midi_file.filename).name
        with midi_path.open("wb") as destination:
            shutil.copyfileobj(midi_file.file, destination)
        xml_path = job_dir / "score.musicxml"
        pdf_path = job_dir / "score.pdf"
        bpm, signature = convert_midi(midi_path, xml_path, pdf_path, settings)
    except (ValueError, RuntimeError) as error:
        raise HTTPException(422, str(error)) from error
    except Exception as error:
        raise HTTPException(422, f"Could not convert this MIDI file: {error}") from error
    return JSONResponse(
        {
            "job_id": job_id,
            "musicxml_url": f"/api/files/{job_id}/score.musicxml",
            "pdf_url": f"/api/files/{job_id}/score.pdf",
            "tempo_bpm": round(bpm, 1),
            "time_signature": signature,
        }
    )


@app.get("/api/files/{job_id}/{filename}")
def download(job_id: str, filename: str) -> FileResponse:
    if not job_id.isalnum() or filename not in {"score.musicxml", "score.pdf"}:
        raise HTTPException(404)
    path = ARTIFACT_DIR / job_id / filename
    if not path.is_file():
        raise HTTPException(404)
    media_type = (
        "application/pdf"
        if filename.endswith(".pdf")
        else "application/vnd.recordare.musicxml+xml"
    )
    return FileResponse(path, media_type=media_type, filename=filename)


app.mount("/", StaticFiles(directory=BASE_DIR / "frontend", html=True), name="frontend")
