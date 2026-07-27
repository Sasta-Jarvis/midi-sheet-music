import os
import shutil
import subprocess
from pathlib import Path


def render_pdf(musicxml: Path, output: Path) -> None:
    executable = next(
        (
            candidate
            for candidate in ("musescore", "musescore3", "mscore")
            if shutil.which(candidate)
        ),
        None,
    )
    if executable is None:
        raise RuntimeError("MuseScore CLI is not installed.")
    environment = {**os.environ, "QT_QPA_PLATFORM": "offscreen", "XDG_RUNTIME_DIR": "/tmp/runtime"}
    Path(environment["XDG_RUNTIME_DIR"]).mkdir(mode=0o700, exist_ok=True)
    subprocess.run(
        [executable, "-o", str(output), str(musicxml)],
        check=True,
        timeout=60,
        env=environment,
        capture_output=True,
    )
