"""Create reproducible paper crops and reconcile exported text against native objects."""
import argparse
import json
import shutil
import subprocess
import tempfile
import unicodedata
from pathlib import Path
from PIL import Image
from decktool import Presentation, sha, write


def crop(pdf, page, box, target):
    left, top, right, bottom = box
    if page < 1 or not (0 <= left < right <= 1 and 0 <= top < bottom <= 1):
        raise ValueError('Check 1-based page and normalized left top right bottom')
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.suffix.lower() != '.png':
        raise ValueError('Choose a PNG output')
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp)/'page'
        subprocess.run(['pdftoppm','-f',str(page),'-l',str(page),'-singlefile',
                        '-scale-to','3200','-png',str(pdf),str(prefix)],check=True,timeout=60)
        with Image.open(prefix.with_suffix('.png')) as im:
            rect = [round(v*d) for v,d in zip(box, im.size*2)]
            im.crop(rect).save(target)
    record = dict(file=str(pdf.resolve()), pdf_page=page, normalized_ltrb=box,
                  pixels_ltrb=rect, source_sha256=sha(pdf), image_sha256=sha(target))
    write(target.with_suffix('.crop.json'), record)
    return record


def clean(value):
    return ''.join(unicodedata.normalize('NFKC',value).replace('\u00ad','').split())


def fragments(shapes):
    for sh in shapes:
        if hasattr(sh,'shapes'):
            yield from fragments(sh.shapes)
        if sh.has_text_frame:
            for p in sh.text_frame.paragraphs:
                if p.text.strip():
                    yield sh.name,p.text
        if sh.has_table:
            for row in sh.table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        yield sh.name,cell.text


def compare(deck,pdf,target):
    prs = Presentation(deck)
    if shutil.which('pdftotext'):
        raw = subprocess.run(['pdftotext','-enc','UTF-8',str(pdf),'-'],
                             check=True,capture_output=True,timeout=60).stdout.decode()
        pages = raw.split('\f')
        if pages and not pages[-1].strip():
            pages.pop()
    else:
        from pypdf import PdfReader
        pages = [p.extract_text() or '' for p in PdfReader(pdf).pages]
    review=[]
    for i,slide in enumerate(prs.slides):
        actual=clean(pages[i]) if i<len(pages) else ''
        missing=[dict(shape=name,text=t) for name,t in fragments(slide.shapes)
                 if clean(t) not in actual]
        review.append(dict(slide=i+1,unmatched=missing,empty_text_layer=not actual))
    result=dict(deck_sha256=sha(deck),pdf_sha256=sha(pdf),pdf_pages=len(pages),
                slide_count=len(prs.slides),pages=review,
                review_needed=len(pages)!=len(prs.slides) or any(
                    p['unmatched'] or p['empty_text_layer'] for p in review),
                scope='Text presence only. Inspect graphics, reading order, repeated values and clipping visually.')
    write(target,result)
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='mode',required=True)
    c=sub.add_parser('crop')
    c.add_argument('pdf',type=Path)
    c.add_argument('page',type=int)
    c.add_argument('box',nargs=4,type=float)
    c.add_argument('target',type=Path)
    v=sub.add_parser('compare')
    for key in ('deck','pdf','target'):
        v.add_argument(key,type=Path)
    args=vars(parser.parse_args())
    fn=crop if args.pop('mode')=='crop' else compare
    print(json.dumps(fn(**args),ensure_ascii=False))
