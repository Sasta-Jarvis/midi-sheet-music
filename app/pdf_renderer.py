from io import BytesIO
from pathlib import Path

import verovio
from pypdf import PdfReader, PdfWriter


def render_pdf(musicxml: Path, output: Path) -> None:
    """Engrave MusicXML to a vector PDF without an external notation program."""
    import cairosvg

    toolkit = verovio.toolkit()
    toolkit.setOptions(
        {
            "adjustPageHeight": True,
            "breaks": "auto",
            "footer": "none",
            "header": "none",
            "pageHeight": 2970,
            "pageWidth": 2100,
            "scale": 36,
        }
    )
    if not toolkit.loadFile(str(musicxml)):
        raise RuntimeError("Verovio could not read the generated MusicXML.")

    writer = PdfWriter()
    for page_number in range(1, toolkit.getPageCount() + 1):
        svg = toolkit.renderToSVG(page_number)
        page_pdf = cairosvg.svg2pdf(bytestring=svg.encode("utf-8"))
        writer.add_page(PdfReader(BytesIO(page_pdf)).pages[0])

    if not writer.pages:
        raise RuntimeError("The generated score has no printable pages.")
    with output.open("wb") as destination:
        writer.write(destination)
