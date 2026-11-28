#!/usr/bin/env python3
"""Validate core result structure without third-party packages."""
import argparse,json,sys
from pathlib import Path
REQ={'schema_version','input','task','result','quality_control','runtime','uncertainty'}; EV={'evidence_id','claim_id','claim','evidence_type','source_file','source_excerpt','evidence_relation','confidence','verification_status'}
CATEGORIES={'Directly reported','Reasonable interpretation','Author interpretation','Author speculation','Not reported','Unable to determine'}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('result'); ap.add_argument('--markdown'); ap.add_argument('--skill-root'); a=ap.parse_args(); errors=[]; warnings=[]
 try:r=json.loads(Path(a.result).read_text(encoding='utf-8'))
 except Exception as e: print(json.dumps({'valid':False,'errors':[f'invalid_json: {e}']})); return 1
 if not isinstance(r,dict): errors.append('root must be object')
 else:
  errors += [f'missing root field: {x}' for x in sorted(REQ-set(r))]
  if r.get('schema_version')!='1.0': errors.append('schema_version must be 1.0')
  if r.get('runtime',{}).get('status') not in {'success','partial','unable_to_determine','refused'}: errors.append('invalid runtime.status')
  for e in r.get('result',{}).get('evidence_ledger',[]):
   missing=EV-set(e); errors += [f'{e.get("evidence_id","?")}: missing {x}' for x in sorted(missing)]
   if 'claim_category' in e and e['claim_category'] not in CATEGORIES: errors.append(f'{e.get("evidence_id","?")}: invalid claim_category')
  if a.markdown:
   text=Path(a.markdown).read_text(encoding='utf-8');
   for h in ('# Paper card','## Evidence ledger'): 
    if h not in text: errors.append(f'markdown missing {h}')
   import re
   declared=dict(re.findall(r'^\| (e\d+) \| (Directly reported|Reasonable interpretation|Author interpretation|Author speculation|Not reported|Unable to determine) \|',text,re.M))
   ledger={e['evidence_id']:e for e in r.get('result',{}).get('evidence_ledger',[])}
   for eid in set(re.findall(r'\be\d{2,}\b',text)):
    if eid not in ledger: errors.append(f'{eid}: Markdown reference missing from ledger')
   for eid,category in declared.items():
    if eid not in ledger or ledger[eid].get('claim_category')!=category: errors.append(f'{eid}: Markdown/JSON category mismatch')
  if a.skill_root:
   root=Path(a.skill_root)
   for f in ('SKILL.md','README.md','templates/result.schema.json','scripts/document_inspector.py','scripts/anchor_validator.py'):
    if not (root/f).is_file(): errors.append(f'missing resource: {f}')
 print(json.dumps({'valid':not errors,'errors':errors,'warnings':warnings},ensure_ascii=False,indent=2)); return 0 if not errors else 1
if __name__=='__main__':sys.exit(main())
