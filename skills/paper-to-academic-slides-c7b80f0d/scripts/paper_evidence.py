"""Index actual PDF pages or verify source excerpts in a plan. No semantic certification.
python paper_evidence.py index paper.pdf output.json
python paper_evidence.py verify plan.json output.json
Requires pypdf; no network access. Page numbers are one-based PDF pages.
"""
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path
from pypdf import PdfReader

def normalize(text):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', text)).strip()

def index(path):
    path=Path(path).resolve()
    reader=PdfReader(path)
    if reader.is_encrypted and not reader.decrypt(''):
        raise ValueError('Encrypted PDF requires an authorized password; do not bypass it')
    pages=[]
    for i,page in enumerate(reader.pages,1):
        text=page.extract_text() or ''
        pages.append({'pdf_page':i,'text':text,'needs_visual_or_ocr_review':len(text.strip())<40})
    return {'file':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'pages':pages}

def verify(path):
    path=Path(path).resolve()
    plan=json.loads(path.read_text(encoding='utf-8-sig'))
    cache,checks={},[]
    for i,slide in enumerate(plan.get('slides',[]),1):
        for source in slide.get('sources',[]):
            rec={'slide':i,'claim':source.get('claim'),'file':source.get('file'),'pdf_page':source.get('pdf_page')}
            try:
                file=Path(source['file'])
                if not file.is_absolute(): file=path.parent/file
                file=file.resolve()
                if file.suffix.lower()!='.pdf':
                    rec.update(status='manual_review',reason='Non-PDF source; verify the actual data or source slide')
                else:
                    if file not in cache: cache[file]=index(file)
                    pages=cache[file]['pages']
                    page=source.get('pdf_page')
                    if type(page)!=int or not 1<=page<=len(pages):
                        rec.update(status='error',reason='Missing or out-of-range PDF page')
                    elif not source.get('excerpt'):
                        rec.update(status='manual_review',reason='No excerpt; inspect figure/table/data locator directly')
                    elif normalize(source['excerpt']) in normalize(pages[page-1]['text']):
                        rec.update(status='text_match',reason='Excerpt occurs on cited page; interpretation still needs review')
                    else:
                        rec.update(status='manual_review',reason='Excerpt not matched; inspect reading order/OCR or correct citation')
            except Exception as error:
                rec.update(status='error',reason=str(error))
            checks.append(rec)
    return {'checks':checks,'source_hashes':{str(p):v['sha256'] for p,v in cache.items()},
            'unresolved':sum(c['status']!='text_match' for c in checks),
            'scientific_validation':'Not performed; literal matching cannot establish support or scope.'}

if __name__=='__main__':
    mode,src,dest=sys.argv[1:]
    if mode not in ('index','verify'): raise SystemExit('Use index or verify')
    result=index(src) if mode=='index' else verify(src)
    target=Path(dest); target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'output':str(target),'pages':len(result.get('pages',[])),
                      'unresolved':result.get('unresolved')},ensure_ascii=False))
