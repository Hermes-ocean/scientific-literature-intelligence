#!/usr/bin/env python3
"""Real LibreOffice export with fresh staging; never substitutes synthetic previews."""
import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
import time
from pathlib import Path


def render(deck, outdir):
    deck, outdir = Path(deck).resolve(), Path(outdir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    report = {"input": str(deck), "status": "failed", "pdf": None, "pngs": [],
              "commands": [], "visual_review": "not performed by converter"}
    def command(argv, timeout=120):
        start = time.monotonic()
        try:
            proc = subprocess.run(argv, capture_output=True, text=True, errors="replace", timeout=timeout)
            item = {"argv": argv, "returncode": proc.returncode,
                    "stdout": proc.stdout, "stderr": proc.stderr}
        except (OSError, subprocess.TimeoutExpired) as exc:
            item = {"argv": argv, "returncode": -1, "error": str(exc)}
        item["seconds"] = round(time.monotonic()-start, 2)
        report["commands"].append(item)
        return item["returncode"] == 0
    try:
        if not deck.is_file():
            raise ValueError(f"Input missing: {deck}")
        report["input_sha256"] = hashlib.sha256(deck.read_bytes()).hexdigest()
        office = shutil.which("libreoffice") or shutil.which("soffice")
        if not office:
            raise ValueError("LibreOffice not found; use the actual office-renderer from resources.yaml")
        command([office, "--version"], 10)
        with tempfile.TemporaryDirectory(prefix="evidence_render_") as temporary:
            temp = Path(temporary)
            profile = (temp/'profile').as_uri()
            if not command([office, '-env:UserInstallation='+profile, '--headless', '--convert-to',
                            'pdf', '--outdir', str(temp), str(deck)]):
                raise ValueError("Office export failed; see command log")
            pdf = temp/(deck.stem+'.pdf')
            if not pdf.is_file() or not pdf.read_bytes().startswith(b'%PDF'):
                raise ValueError("Exporter returned without a valid fresh PDF")
            target = outdir/pdf.name
            if target == deck:
                raise ValueError("Refusing to overwrite input")
            shutil.copy2(pdf, target)
            report.update(pdf=str(target), status="pdf_only")
            try:
                import fitz
            except ImportError:
                fitz = None
            if fitz is not None:
                with fitz.open(pdf) as doc:
                    report["pdf_page_count"] = len(doc)
                    for index, page in enumerate(doc, 1):
                        image = outdir/f'slide-{index:03}.png'
                        page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5)).save(image)
                        report["pngs"].append(str(image))
            elif shutil.which('pdftoppm'):
                prefix = str(temp/'slide')
                if command([shutil.which('pdftoppm'), '-scale-to', '1600', '-png', str(pdf), prefix]):
                    for image in sorted(temp.glob('slide-*.png')):
                        target = outdir/image.name
                        shutil.copy2(image, target)
                        report["pngs"].append(str(target))
                    report["pdf_page_count"] = len(report["pngs"])
            if report["pngs"]:
                report["status"] = "pdf_and_png"
            else:
                report["warning"] = "PDF exported; PNG renderer unavailable or failed"
    except Exception as exc:
        report["error"] = str(exc)
    finally:
        (outdir/'render-log.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('deck')
    parser.add_argument('--outdir', required=True)
    args = parser.parse_args()
    result = render(args.deck, args.outdir)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result['status'] == 'pdf_and_png' else 1)
