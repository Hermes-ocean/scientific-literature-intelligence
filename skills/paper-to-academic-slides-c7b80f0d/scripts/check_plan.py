"""Check evidence coverage and slide constraints before expensive construction.

python check_plan.py plan.json --out plan-check.json
Sources are checked for existence/locator completeness, never for scientific truth.
"""
import argparse
import json
from pathlib import Path


def check(path):
    path = Path(path).resolve()
    plan = json.loads(path.read_text(encoding='utf-8-sig'))
    issues = []
    def issue(level, kind, slide=None, **extra):
        issues.append(dict(level=level, kind=kind, slide=slide, **extra))
    def exists(value):
        p = Path(value)
        return (p if p.is_absolute() else path.parent / p).is_file()
    if not plan.get('template') or not exists(plan['template']):
        issue('error', 'missing_template')
    slides = plan.get('slides', [])
    if not slides:
        issue('error', 'no_slides')
    # Retained template slides are counted by decktool audit, not guessed here.
    if not plan.get('keep_template_slides') and plan.get('expected_slides') is not None:
        if len(slides) != plan['expected_slides']:
            issue('error', 'slide_count', actual=len(slides), expected=plan['expected_slides'])
    total_seconds = 0
    seen = set()
    for i, slide in enumerate(slides, 1):
        if not isinstance(slide.get('layout'), int) or slide['layout'] < 0:
            issue('error', 'missing_layout', i)
        title = slide.get('title', '').strip()
        if title and title in seen:
            issue('warning', 'repeated_claim_title', i)
        seen.add(title)
        sources = slide.get('sources', [])
        if not sources and not slide.get('source_exception'):
            issue('error', 'missing_source', i)
        for source in sources:
            if not isinstance(source, dict):
                issue('error', 'source_must_be_record', i)
                continue
            if not source.get('file') or not exists(source['file']):
                issue('error', 'source_file_missing', i, file=source.get('file'))
            if not any(source.get(k) for k in ('pdf_page', 'section', 'figure', 'table', 'data_locator', 'source_slide')):
                issue('error', 'source_locator_missing', i)
            if not source.get('claim'):
                issue('warning', 'claim_level_mapping_missing', i)
            if not source.get('excerpt') and not source.get('data_locator'):
                issue('warning', 'source_support_excerpt_missing', i)
            page = source.get('pdf_page')
            if page is not None and (not isinstance(page, int) or page < 1):
                issue('error', 'invalid_pdf_page', i)
        if sources and not slide.get('citation'):
            issue('warning', 'no_visible_citation', i)
        if not slide.get('notes') and 'import_slide' not in slide:
            issue('warning', 'missing_speaking_notes', i)
        timing = slide.get('seconds', 0)
        if isinstance(timing, (int, float)) and timing >= 0:
            total_seconds += timing
        else:
            issue('error', 'invalid_timing', i)
        for element in slide.get('elements', []):
            if element.get('type') == 'image' and (not element.get('path') or not exists(element['path'])):
                issue('error', 'missing_figure_asset', i)
        imp = slide.get('import_slide')
        if imp and (not imp.get('path') or not exists(imp['path'])):
            issue('error', 'missing_starting_deck', i)
    limit = plan.get('duration_seconds')
    if limit and total_seconds > limit:
        issue('warning', 'speaking_time_exceeds_budget', seconds=total_seconds, budget=limit)
    return {'pass': not any(x['level'] == 'error' for x in issues), 'slides': len(slides),
            'planned_seconds': total_seconds, 'issues': issues,
            'scope': 'Presence and coverage only; compare claims to actual sources and inspect renders separately.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan')
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    report = check(args.plan)
    target = Path(args.out)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False))
    raise SystemExit(0 if report['pass'] else 2)
