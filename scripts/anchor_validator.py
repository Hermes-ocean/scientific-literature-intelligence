#!/usr/bin/env python3
"""Check anchor existence/format; it deliberately cannot decide semantic entailment."""
import argparse,json,sys
from pathlib import Path
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('result'); ap.add_argument('--manifest',required=True); a=ap.parse_args()
 r=json.loads(Path(a.result).read_text(encoding='utf-8')); m=json.loads(Path(a.manifest).read_text(encoding='utf-8')); errors=[]; warnings=[]
 # Prefer the manifest's canonical identifier. Caption labels often use
 # journal-specific forms such as "Fig. 1" while ledgers use "Figure 1".
 figure_ids={str(x.get('figure_id','')).casefold() for x in m.get('figures',[]) if x.get('figure_id')}
 figure_labels=' '.join(str(x.get('label','')).casefold() for x in m.get('figures',[]))
 tables=' '.join(str(x.get('label','')).casefold() for x in m.get('tables',[])); pages=m.get('pages_detected',1)
 normalized_path=Path(m.get('normalised_text','')); lines=normalized_path.read_text(encoding='utf-8').splitlines() if normalized_path.is_file() else []
 page_by_line={}; current=1
 for number,line in enumerate(lines,1):
  if line.startswith('[[PDF_PAGE:') and line.endswith(']]'):
   try: current=int(line[11:-2])
   except ValueError: pass
  page_by_line[number]=current
 for e in r.get('result',{}).get('evidence_ledger',[]):
  tag=e.get('evidence_id','?'); p=e.get('page_number')
  if p is not None and (not isinstance(p,int) or p<1 or p>pages): errors.append(f'{tag}: invalid page_number')
  line=e.get('normalized_line_start')
  if line is not None:
   if not isinstance(line,int) or line < 1 or line > len(lines): errors.append(f'{tag}: invalid normalized_line_start')
   elif p is not None and page_by_line.get(line) != p: errors.append(f'{tag}: page_number disagrees with normalized line')
  elif e.get('paragraph_id') is None and p is not None and not (e.get('section') or e.get('source_excerpt')):
   warnings.append(f'{tag}: page has no finer-grained locator')
  if not (e.get('source_excerpt') or e.get('section') or p): errors.append(f'{tag}: no usable locator')
  if e.get('figure_id') and e['figure_id'].casefold() not in figure_ids and e['figure_id'].casefold() not in figure_labels: warnings.append(f'{tag}: figure not detected in manifest')
  if e.get('table_id') and e['table_id'].lower() not in tables: warnings.append(f'{tag}: table not detected in manifest')
 report={'valid':not errors,'errors':errors,'warnings':warnings,'limitation':'Format/location checks do not establish semantic support.'}; print(json.dumps(report,ensure_ascii=False,indent=2)); return 0 if not errors else 1
if __name__=='__main__': sys.exit(main())
