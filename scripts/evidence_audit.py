"""Strict source/Schema audit plus explicitly limited semantic risk flags."""
import argparse,json,re
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[1]
def audit(result,manifest,markdown=''):
 errors=[];manual=[]
 schema=json.loads((ROOT/'templates/result.schema.json').read_text(encoding='utf-8'))
 errors += ['schema: '+x.message for x in Draft202012Validator(schema).iter_errors(result)]
 entries=result.get('result',{}).get('evidence_ledger',[]);ids=[e.get('evidence_id') for e in entries]
 if len(set(ids))!=len(ids):errors.append('duplicate_evidence_id')
 path=Path(manifest['normalised_text']);path=path if path.is_absolute() else ROOT/path
 lines=path.read_text(encoding='utf-8').splitlines();pages={};p=1
 for i,line in enumerate(lines,1):
  m=re.fullmatch(r'\[\[PDF_PAGE:(\d+)\]\]',line)
  if m:p=int(m.group(1))
  pages[i]=p
 figs={x.get('figure_id',x['label'].split('.')[0]):x for x in manifest.get('figures',[])}
 norm=lambda s:re.sub(r'\s+',' ',s).strip().casefold()
 for e in entries:
  eid=e.get('evidence_id');start=e.get('normalized_line_start');end=e.get('normalized_line_end',start);page=e.get('page_number');excerpt=e.get('source_excerpt','')
  if page and not 1<=page<=manifest['pages_detected']:errors.append(f'{eid}: page_out_of_range')
  if start:
   if not isinstance(start,int) or not isinstance(end,int) or not 1<=start<=end<=len(lines):errors.append(f'{eid}: line_out_of_range');continue
   if page and pages[start]!=page:errors.append(f'{eid}: page_line_mismatch')
   source=' '.join(lines[start-1:end])
  else:source=' '.join(x for i,x in enumerate(lines,1) if not page or pages[i]==page)
  if excerpt and norm(excerpt) not in norm(source):errors.append(f'{eid}: excerpt_mismatch')
  figure=e.get('figure_id');panels=re.findall(r'[A-Z]',e.get('panel_id') or '')
  if figure:
   if figure not in figs:errors.append(f'{eid}: nonexistent_figure')
   elif any(panel not in figs[figure].get('panel_ids',[]) for panel in panels):errors.append(f'{eid}: nonexistent_panel')
  category=e.get('claim_category');claim=e.get('claim','')
  if category in ('Author interpretation','Author speculation','Reasonable interpretation'):manual.append(f'{eid}: interpretation attribution/entailment requires review')
  if category in ('Not reported','Unable to determine') and re.search(r'\b(proves?|confirmed|established|definitely)\b',claim,re.I):errors.append(f'{eid}: uncertain_claim_asserted_as_fact')
  # Risk flags never claim to establish general semantic correctness.
  if re.search(r'P=0\.06\b',re.sub(r'\s+','',source),re.I) and re.search(r'(?<!not )statistically significant',claim,re.I):errors.append(f'{eid}: p006_significance_overclaim')
  if 'FITC' in source and re.search(r'(GLP-1|Exendin-4)',claim,re.I) and re.search(r'\b(intact|complete)\b',claim,re.I) and not re.search(r'not|cannot|does not',claim,re.I):errors.append(f'{eid}: tracer_to_therapeutic_overclaim')
  manual.append(f'{eid}: scientific entailment not automatically established')
 ledger={e['evidence_id']:e for e in entries}
 for eid in set(re.findall(r'\be\d{2,}\b',markdown)):
  if eid not in ledger:errors.append(f'{eid}: unknown_markdown_evidence_id')
 for eid,cat in re.findall(r'^\| (e\d+) \| ([^|]+?) \|',markdown,re.M):
  if eid in ledger and cat in ('Directly reported','Reasonable interpretation','Author interpretation','Author speculation','Not reported','Unable to determine') and cat!=ledger[eid].get('claim_category'):errors.append(f'{eid}: category_mismatch')
 def refs(obj):
  if isinstance(obj,dict):
   if 'evidence_ids' in obj:
    for eid in obj['evidence_ids']:
     if eid not in ledger:errors.append(f'{eid}: invalid_structured_reference')
   for val in obj.values():refs(val)
  elif isinstance(obj,list):
   for val in obj:refs(val)
 refs(result.get('result',{}))
 return {'valid':not errors,'errors':errors,'manual_review_required':manual,'semantic_status':'requires_review','limitation':'Rules detect selected risks; passing is not scientific entailment.'}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('result');ap.add_argument('--manifest',required=True);ap.add_argument('--markdown');a=ap.parse_args();report=audit(json.loads(Path(a.result).read_text(encoding='utf-8')),json.loads(Path(a.manifest).read_text(encoding='utf-8')),Path(a.markdown).read_text(encoding='utf-8') if a.markdown else '');print(json.dumps(report,ensure_ascii=False,indent=2));return 0 if report['valid'] else 1
if __name__=='__main__':raise SystemExit(main())
