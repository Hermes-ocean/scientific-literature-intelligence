"""Check plan evidence and final artifact existence; never certify scientific truth.
Usage: python evidence_gate.py plan.json --output-dir /app/output
Sources resolve relative to plan.json. Exits 2 on missing required evidence/artifacts.
"""
import argparse
import hashlib
import json
from pathlib import Path

def check(plan_path, output_dir):
    plan_path, output_dir = Path(plan_path), Path(output_dir)
    plan = json.loads(plan_path.read_text(encoding='utf-8-sig'))
    errors, warnings = [], []
    pages = plan.get('slides', [])
    def error(slide, message):
        errors.append({'slide': slide, 'message': message})
    for i, page in enumerate(pages, 1):
        if not page.get('notes', '').strip() and not page.get('import_slide'):
            error(i, 'Missing speaking notes')
        sources = page.get('sources', [])
        if not sources and not page.get('source_exception'):
            error(i, 'No source mapping or justified nonfactual-page exception')
        for s in sources:
            if not isinstance(s, dict):
                error(i, 'Source must be a record'); continue
            if not s.get('claim'):
                error(i, 'Source lacks specific linked claim')
            if not any(s.get(k) for k in ('pdf_page', 'section', 'figure', 'table', 'data_locator')):
                error(i, 'Source lacks a precise locator')
            path = Path(s.get('file', ''))
            path = path if path.is_absolute() else plan_path.parent / path
            if not s.get('file') or not path.is_file():
                error(i, 'Missing source file: '+str(path))
            if not s.get('excerpt') and not s.get('data_locator'):
                warnings.append({'slide': i, 'message': 'Add verified excerpt or cell/data locator'})
        if sources and not page.get('citation'):
            warnings.append({'slide': i, 'message': 'Check that visible citations exist in native page content'})
    required = ['result.json', 'evidence.json', 'page-review.json']
    for name in required:
        file = output_dir/name
        if not file.is_file(): error(None, 'Missing '+name)
        else:
            try:
                value = json.loads(file.read_text(encoding='utf-8-sig'))
                if name == 'result.json' and (not isinstance(value, dict) or value.get('case_id') != plan.get('case_id')):
                    error(None, 'result.json case_id mismatch')
            except (ValueError, OSError): error(None, 'Invalid JSON: '+name)
    decks = list(output_dir.rglob('*.pptx'))
    if not decks: error(None, 'Missing editable deck')
    for deck in decks:
        try:
            from pptx import Presentation
            prs = Presentation(deck)
            if plan.get('expected_slides') is not None and len(prs.slides) != plan['expected_slides']:
                error(None, 'Deck slide count mismatch: '+str(deck))
        except Exception as exc: error(None, 'Unreadable deck: '+str(exc))
    if not list(output_dir.rglob('*.pdf')) and not list(output_dir.rglob('*.png')):
        error(None, 'Missing real rendered previews')
    for preview in list(output_dir.rglob('*.pdf')) + list(output_dir.rglob('*.png')):
        magic = b'%PDF-' if preview.suffix == '.pdf' else b'\x89PNG\r\n\x1a\n'
        if not preview.read_bytes().startswith(magic): error(None, 'Invalid preview signature: '+str(preview))
    artifacts = [{'path': str(p.relative_to(output_dir)), 'bytes': p.stat().st_size,
                  'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
                 for p in sorted(output_dir.rglob('*')) if p.is_file() and p.name != 'delivery-check.json']
    return {'case_id': plan.get('case_id'), 'evidence_and_existence_pass': not errors,
            'errors': errors, 'warnings': warnings, 'artifacts': artifacts,
            'limits': 'Existence and mapping checks only. Agent must verify source truth, original output_contract, actual preview validity and every slide visually.'}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan'); parser.add_argument('--output-dir', required=True)
    args = parser.parse_args()
    report = check(args.plan, args.output_dir)
    out = Path(args.output_dir); out.mkdir(parents=True, exist_ok=True)
    (out/'delivery-check.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False))
    raise SystemExit(0 if report['evidence_and_existence_pass'] else 2)
