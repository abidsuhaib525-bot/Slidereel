"""
render.py — static previews of every keyframe (LibreOffice cannot play Morph,
but every slide IS a keyframe, so the stills show exactly where things land).

    python3 render.py deck.pptx outdir [--cols 4]

Writes outdir/slide-NN.png and outdir/contact.png (grid of all slides).
Note: LibreOffice ignores some effects (glass bg fill, glow, soft edges);
PowerPoint will look better, never worse, than these previews. Without LibreOffice the
script falls back to Spire.Presentation (pip install Spire.Presentation) — its free trial
stamps an "Evaluation Warning" strip on previews, so use it for layout QA only.
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

import cv2
import numpy as np


def find_soffice():
    """LibreOffice on Linux, macOS or Windows (PATH first, then the usual install folders)."""
    for name in ("soffice", "libreoffice"):
        p = shutil.which(name)
        if p:
            return p
    for p in ("/Applications/LibreOffice.app/Contents/MacOS/soffice",
              r"C:\Program Files\LibreOffice\program\soffice.exe",
              r"C:\Program Files (x86)\LibreOffice\program\soffice.exe"):
        if os.path.exists(p):
            return p
    return None


def _pdf_to_pngs(pdf, outdir):
    if shutil.which("pdftoppm"):
        subprocess.run(["pdftoppm", "-png", "-r", "60", pdf, os.path.join(outdir, "slide")], check=True,
                       stderr=subprocess.DEVNULL)
        return
    try:
        import fitz  # PyMuPDF
    except ImportError:
        raise SystemExit("render: needs poppler's pdftoppm or `pip install pymupdf` to rasterise the PDF")
    doc = fitz.open(pdf)
    for i, page in enumerate(doc, 1):
        page.get_pixmap(dpi=60).save(os.path.join(outdir, f"slide-{i:02d}.png"))


def _render_spire(pptx, outdir):
    """Fallback when LibreOffice is absent: Spire.Presentation rasterises each slide directly
    (its PDF export caps at 10 pages in the trial, but per-slide images do not)."""
    from spire.presentation import Presentation
    prs = Presentation()
    prs.LoadFromFile(pptx)
    try:
        for i in range(prs.Slides.Count):
            img = prs.Slides[i].SaveAsImage()
            with open(os.path.join(outdir, f"slide-{i + 1:02d}.png"), "wb") as f:
                f.write(bytes(img.ToArray()))
    finally:
        prs.Dispose()
    print("render: LibreOffice not found — used Spire.Presentation (trial watermark strip on previews)")


def render(pptx, outdir, cols=4):
    os.makedirs(outdir, exist_ok=True)
    for f in glob.glob(os.path.join(outdir, "slide-*.png")):
        os.remove(f)
    soffice = find_soffice()
    if soffice:
        tmp = tempfile.mkdtemp()
        subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", tmp, pptx],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
        pdf = glob.glob(os.path.join(tmp, "*.pdf"))[0]
        _pdf_to_pngs(pdf, outdir)
    else:
        try:
            _render_spire(pptx, outdir)
        except ImportError:
            raise SystemExit("render: LibreOffice not found — install it for previews, or "
                             "`pip install Spire.Presentation` for watermarked previews "
                             "(the deck itself is fine; previews are optional QA)")
    files = sorted(glob.glob(os.path.join(outdir, "slide-*.png")),
                   key=lambda f: int(os.path.basename(f)[6:-4]))
    tiles = []
    for i, f in enumerate(files, 1):
        im = cv2.imread(f)
        im = cv2.resize(im, (480, 270), interpolation=cv2.INTER_AREA)
        cv2.rectangle(im, (434, 244), (480, 270), (0, 0, 0), -1)
        cv2.putText(im, str(i), (440, 263), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
        tiles.append(cv2.copyMakeBorder(im, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=(128, 128, 128)))
    while len(tiles) % cols:
        tiles.append(np.full_like(tiles[0], 40))
    rows = [np.hstack(tiles[r:r + cols]) for r in range(0, len(tiles), cols)]
    cv2.imwrite(os.path.join(outdir, "contact.png"), np.vstack(rows))
    print(f"{len(files)} slides -> {outdir}/contact.png")


if __name__ == "__main__":
    cols = int(sys.argv[sys.argv.index("--cols") + 1]) if "--cols" in sys.argv else 4
    render(sys.argv[1], sys.argv[2], cols)
