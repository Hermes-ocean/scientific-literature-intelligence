"""Lossless package-local text edits with optimistic checks and part-level diff.

Usage: python local_edit.py source.pptx edits.json output.pptx
edits.json: [{"slide":1,"old":"Exact run text","new":"Replacement"}]
Only unique exact a:t runs are accepted; ambiguous/multi-run edits require Agent review.
"""
import hashlib
import json
import posixpath
import sys
import zipfile
from pathlib import Path
from lxml import etree

def edit(source, changes, target):
    source, target = Path(source), Path(target)
    if source.resolve() == target.resolve():
        raise ValueError('Use a new version; never overwrite the input')
    with zipfile.ZipFile(source) as z:
        original = {n: z.read(n) for n in z.namelist()}
    modified = dict(original)
    records = []
    ns = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
          'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
    presentation = etree.fromstring(original['ppt/presentation.xml'])
    relationships = etree.fromstring(original['ppt/_rels/presentation.xml.rels'])
    targets = {r.get('Id'): r.get('Target') for r in relationships}
    ordered = []
    for slide in presentation.xpath('./p:sldIdLst/p:sldId', namespaces=ns):
        target_part = targets[slide.get('{'+ns['r']+'}id')]
        ordered.append(target_part.lstrip('/') if target_part.startswith('/') else
                       posixpath.normpath(posixpath.join('ppt', target_part)))
    for change in changes:
        index = int(change['slide'])
        if not 1 <= index <= len(ordered):
            raise ValueError('Slide index outside actual presentation order')
        name = ordered[index - 1]
        root = etree.fromstring(modified[name])
        matches = root.xpath('//a:t[text()=$old]', namespaces={
            'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'}, old=change['old'])
        if len(matches) != 1:
            raise ValueError('Expected one exact run in %s; found %d' % (name, len(matches)))
        matches[0].text = change['new']
        modified[name] = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)
        records.append(change)
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in modified.items():
            z.writestr(name, data)
    changed = [n for n in original if original[n] != modified[n]]
    report = {'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
              'output_sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
              'changed_parts': changed, 'unchanged_parts': len(original)-len(changed),
              'edits': records, 'render_review': 'not_performed',
              'limitation': 'Part-level invariance does not certify scientific correctness or text fit.'}
    target.with_suffix('.diff.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    return report

if __name__ == '__main__':
    print(json.dumps(edit(sys.argv[1], json.loads(Path(sys.argv[2]).read_text(encoding='utf-8')), sys.argv[3])))
