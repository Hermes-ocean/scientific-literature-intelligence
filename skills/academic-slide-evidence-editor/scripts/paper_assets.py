"""Extract page-addressed text or a verified page-region image from a real PDF.
Optional dependency: PyMuPDF>=1.24. No OCR or scientific interpretation implied.
"""
import argparse
import hashlib
import json
from pathlib import Path

def extract(pdf, out, page=None, box=None, dpi=180):
    import fitz
    pdf, out = Path(pdf), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    manifest = {'source': str(pdf.resolve()), 'sha256': hashlib.sha256(pdf.read_bytes()).hexdigest(), 'pages': []}
    with fitz.open(pdf) as doc:
        if page is not None and not 1 <= page <= len(doc):
            raise ValueError('page is 1-based and must exist')
        if dpi < 72 or dpi > 600: raise ValueError('dpi must be 72..600')
        for index in ([page-1] if page else range(len(doc))):
            p = doc[index]
            text = p.get_text(sort=True)
            txt = out / ('page-%03d.txt' % (index+1)); txt.write_text(text, encoding='utf-8')
            rec = {'pdf_page': index+1, 'text_file': str(txt), 'text_chars': len(text.strip()),
                   'needs_ocr_review': len(text.strip()) < 30}
            if page:
                clip = p.rect
                if box:
                    if len(box) != 4 or not (0 <= box[0] < box[2] <= 1 and 0 <= box[1] < box[3] <= 1):
                        raise ValueError('box is normalized x0,y0,x1,y1 within page')
                    clip = fitz.Rect(p.rect.x0+box[0]*p.rect.width,p.rect.y0+box[1]*p.rect.height,
                                     p.rect.x0+box[2]*p.rect.width,p.rect.y0+box[3]*p.rect.height)
                img = out / ('page-%03d-region.png' % (index+1))
                p.get_pixmap(clip=clip, dpi=dpi, alpha=False).save(img)
                rec.update(image=str(img), clip_points=list(clip), dpi=dpi,
                           label='Source page crop; verify panel, caption, axes and legend visually')
            manifest['pages'].append(rec)
    (out/'source-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    return manifest

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('pdf'); p.add_argument('--out',required=True)
    p.add_argument('--page',type=int); p.add_argument('--box',type=float,nargs=4); p.add_argument('--dpi',type=int,default=180)
    a=p.parse_args()
    if a.box and not a.page: p.error('--box requires --page')
    print(json.dumps(extract(a.pdf,a.out,a.page,a.box,a.dpi),ensure_ascii=False))
