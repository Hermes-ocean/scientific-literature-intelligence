"""Reconcile real files, deck, evidence and preview after the FINAL edit.
Usage: python verify_delivery.py --deck talk.pptx --plan plan.json
       --evidence evidence.json --result result.json --pdf preview/talk.pdf --out delivery-check.json
No score or semantic correctness is inferred from passing these mechanical checks.
"""
import argparse
import hashlib
import json
from pathlib import Path
from pptx import Presentation


def verify(deck, plan, evidence, result, pdf=None):
    deck, plan = Path(deck).resolve(), Path(plan).resolve()
    p = json.loads(plan.read_text(encoding='utf-8-sig'))
    e = json.loads(Path(evidence).read_text(encoding='utf-8-sig'))
    r = json.loads(Path(result).read_text(encoding='utf-8-sig'))
    prs = Presentation(deck)
    issues, manifest = [], []
    def flag(level, kind, **fields):
        issues.append(dict(level=level, kind=kind, **fields))
    def record(path):
        path = Path(path)
        if not path.is_file():
            flag('error', 'missing_artifact', path=str(path))
            return
        data = path.read_bytes()
        manifest.append({'path': str(path.resolve()), 'bytes':len(data),
                         'sha256':hashlib.sha256(data).hexdigest()})
    for f in (deck, plan, evidence, result):
        record(f)
    if r.get('case_id') != p.get('case_id') or not r.get('case_id'):
        flag('error', 'case_id_mismatch')
    pages = e.get('pages', [])
    ids = [page.get('slide') for page in pages]
    if sorted(x for x in ids if isinstance(x,int)) != list(range(1,len(prs.slides)+1)):
        flag('error', 'evidence_page_coverage', expected=len(prs.slides), actual=ids)
    if p.get('expected_slides') is not None and p['expected_slides'] != len(prs.slides):
        flag('error', 'slide_count')
    for i, slide in enumerate(prs.slides, 1):
        notes = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide and slide.notes_slide.notes_text_frame else ''
        spoken = notes.split('SOURCE LOCATORS')[0].strip()
        if not spoken:
            flag('error', 'no_speaking_notes', slide=i)
        elif slide.shapes.title and spoken == slide.shapes.title.text.strip():
            flag('warning', 'notes_only_repeat_title', slide=i)
        page = next((x for x in pages if x.get('slide')==i), {})
        if not page.get('sources') and not page.get('source_exception'):
            flag('error', 'no_evidence', slide=i)
        if not any(s.has_text_frame and s.text.strip() for s in slide.shapes):
            flag('warning', 'no_editable_slide_text', slide=i)
        for source in page.get('sources', []):
            f = Path(source.get('file',''))
            f = f if f.is_absolute() else plan.parent/f
            if not f.is_file():
                flag('error', 'missing_source', slide=i, path=str(f))
    if pdf:
        pdf = Path(pdf)
        record(pdf)
        if pdf.is_file():
            if not pdf.read_bytes().startswith(b'%PDF'):
                flag('error', 'invalid_pdf_header')
            else:
                try:
                    from pypdf import PdfReader
                    reader = PdfReader(pdf)
                    if len(reader.pages) != len(prs.slides):
                        flag('error', 'preview_page_count', actual=len(reader.pages), expected=len(prs.slides))
                except ImportError:
                    flag('warning', 'pdf_page_count_unchecked', reason='pypdf unavailable; use actual renderer or pdfinfo')
                except Exception as error:
                    flag('error', 'pdf_parse_failed', reason=str(error))
            if pdf.stat().st_mtime < deck.stat().st_mtime:
                flag('warning', 'preview_may_predate_deck', reason='Regenerate after final edit; timestamp alone is not proof')
    else:
        flag('error', 'missing_rendered_preview')
    return {'mechanical_pass':not any(x['level']=='error' for x in issues),
            'issues':issues,'artifacts':manifest,'slide_count':len(prs.slides),
            'scientific_review':'not performed by script', 'visual_review':'not performed by script',
            'contract_review':'Agent must check all original output_contract fields and types'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('deck','plan','evidence','result','out'):
        parser.add_argument('--'+key, required=True)
    parser.add_argument('--pdf')
    args = parser.parse_args()
    report = verify(args.deck,args.plan,args.evidence,args.result,args.pdf)
    target = Path(args.out)
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))
    raise SystemExit(0 if report['mechanical_pass'] else 2)
