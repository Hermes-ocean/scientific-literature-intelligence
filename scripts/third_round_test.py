"""Local third-round regression, negative fixtures and review artifact builder."""
import copy,json,subprocess,sys,hashlib
from pathlib import Path
from evidence_audit import audit
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'out/third-round-review';OUT.mkdir(exist_ok=True)
def save(name,obj): (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
manifest_path=ROOT/'out/pdf-regression/Gelli 等 - 2025 - Enhancing intestinal absorption of a macromolecule through engineered probiotic yeast in the murine.manifest.json'
m=json.loads(manifest_path.read_text(encoding='utf-8'));pdf=m['input_file']
schema_path=ROOT/'templates/result.schema.json';schema=json.loads(schema_path.read_text(encoding='utf-8'))
field={'type':'object','required':['status','value','evidence_ids'],'properties':{'status':{'enum':['reported','not_reported','unable_to_determine','not_applicable','conflicting']},'value':{},'evidence_ids':{'type':'array','items':{'type':'string'}}}}
schema['properties']['result']['properties']['paper_card']['additionalProperties']=field
schema['properties']['result']['properties']['sections']['items']={'type':'object','required':['original_heading'],'properties':{'original_heading':{'type':'string'},'evidence_ids':{'type':'array','items':{'type':'string'}},'level':{'type':'integer','minimum':1}}}
schema['properties']['result']['properties']['knowledge_items']['items']={'type':'object','required':['term'],'properties':{'term':{'type':'string'},'evidence_ids':{'type':'array','items':{'type':'string'}}}}
schema_path.write_text(json.dumps(schema,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
r=json.loads((ROOT/'out/end-to-end-gelli-review-2026-11-28/evidence_ledger.json').read_text(encoding='utf-8'));notes=(ROOT/'out/end-to-end-gelli-review-2026-11-28/paper_notes.md').read_text(encoding='utf-8')
clips={'A':[.08,.13,.91,.30],'B':[.08,.30,.49,.50],'C':[.49,.30,.92,.50],'D':[.08,.50,.43,.67],'E':[.43,.50,.93,.68]}
commands=[]
def run(args):
 p=subprocess.run([sys.executable]+args,cwd=ROOT,capture_output=True,text=True,encoding='utf-8');entry={'command':[sys.executable]+args,'exit_code':p.returncode,'stdout':p.stdout,'stderr':p.stderr};commands.append(entry);return entry
run(['scripts/document_inspector.py',pdf,'--output-dir','out/third-round-review/parsed'])
run(['scripts/document_inspector.py','examples/minimal_input.md','--output-dir','out/third-round-review/markdown'])
for panel,clip in clips.items():run(['scripts/render_pdf.py',pdf,'--manifest',str(manifest_path),'--figure','Figure 2','--panel',panel,'--clip']+list(map(str,clip))+['--output',str(OUT/f'images/Figure2{panel}.png')])
e=r['result']['evidence_ledger'][10];e.update(claim_category='Directly reported',claim='Figure 2D reports Papp values (10^-6 cm/s): Sb empty 1.52 ± 0.06; RRL helix 5.77 ± 0.21 (**); Shuffle 1.75 ± 0.08; Penetramax 6.76 ± 0.31 (**); PN159 7.17 ± 0.15 (***).',visual_verification_status='verified',visual_evidence={'page_number':5,'figure_id':'Figure 2','panel_id':'D','image_file':str(OUT/'images/Figure2D.png'),'scope':'Printed table values and symbols read visually, not estimated from plot heights.'})
for record in r['result']['evidence_ledger']:
 if record.get('figure_id')=='Figure 2':record['visual_verification_status']='partial';record['visual_evidence']=record.get('visual_evidence',{'page_number':5,'figure_id':'Figure 2','image_file':str(OUT/'images/page5.png'),'scope':'Figure inspected; exact curve/bar coordinates not digitized.'})
notes=notes.replace('| e11 | Unable to determine |','| e11 | Directly reported |')
notes=notes.replace('Unable to determine：未视觉核验每组图示数值','Printed Papp table now visually checked; see third-round addendum')
notes+='''

## Third-round visual review — supersedes earlier not_performed statements

PDF page 5 (printed 719) rendered and inspected; separate panel crops saved. Rendering alone is not verification. A shows Transwell differentiation, spent-medium addition, TEER measurement and FITC-dextran translocation. B shows TEER change (%) at 30/60/120 min; empty/Shuffle are positive, other strains negative. C shows transported FITC-dextran (μg/ml) across 0–120 min; PN159/Penetramax highest, RRL helix intermediate, empty/Shuffle lower. Error bars are visible in B/C; no precise bar/curve values were digitized. D is a printed numerical table, so its values can be transcribed: empty 1.52 ± 0.06; RRL helix 5.77 ± 0.21 (**); Shuffle 1.75 ± 0.08; Penetramax 6.76 ± 0.31 (**); PN159 7.17 ± 0.15 (***) ×10^-6 cm/s (e11). Caption defines **P<0.01 and ***P<0.001 versus Sb empty; these are reported labels, not re-computed statistics. No stars are visibly assigned to B/C/E in the reviewed page; their significance cannot be inferred from bar appearance. Caption n=3 for spent media, n=2 for EDTA, mean+SEM (e29); replication type remains undetermined. E shows treatment followed by medium-change recovery, TEER (ohm·cm²), with error bars and EDTA remaining lower; exact curves not digitized (e12). e11 category is now Directly reported because the image table was read. Earlier first/second-round visual limitations remain historical statements and are superseded only within this third-round output.

This visual review does not demonstrate intact GLP-1/Exendin-4 absorption, general safety, or a molecular mechanism. Figure 2 visual findings are reported observations, not statistical reanalysis.

Visual/source tension (e09): the Results prose reports >50% TEER reduction for the three active strains, whereas Panel B Penetramax at 60/120 min visually lies closer to -40%. e09 describes what the prose reports, not independently confirmed values for every group/timepoint. The image does not justify a universal >50% statement. Exact bar heights remain undetermined.
'''
r['quality_control']['conflicts'].append('e09: Results >50% wording versus visually smaller Penetramax bars in Figure 2B; quantitative discrepancy requires review.')
r['result']['evidence_ledger'][8]['visual_source_conflict']='Results prose >50% is not confirmed for every Panel B group/timepoint; Penetramax visually closer to -40% at 60/120 min.'
r['quality_control']['anchor_validation']='Strict source/Schema audit executed; see third_audit.json (location checks, not semantic proof)';r['runtime']['status']='partial'
r['runtime']['manual_review_required']=['Scientific entailment and therapeutic generalization require human review.','Curve coordinates were not digitized; statistical tests were not recomputed.','Supplements and PN149/PN159 source discrepancy remain pending.']
r['quality_control']['missing_information']=['insufficient_material: supplementary files absent','unable_to_determine: exact graph coordinates and biological/technical replication type']
save('evidence_ledger.json',r);(OUT/'paper_notes.md').write_text(notes,encoding='utf-8')
tests=[]
for label,path,md in [('minimal',ROOT/'examples/sample_output.json',ROOT/'examples/sample_notes.md'),('first',ROOT/'out/end-to-end-gelli-2026-11-28/evidence_ledger.json',None),('second',ROOT/'out/end-to-end-gelli-review-2026-11-28/evidence_ledger.json',None),('third',OUT/'evidence_ledger.json',OUT/'paper_notes.md')]:
 obj=json.loads(path.read_text(encoding='utf-8'));errs=[x.message for x in Draft202012Validator(schema).iter_errors(obj)];tests.append({'name':label+'_full_schema','passed':not errs,'errors':errs})
 if label in ('first','second','third'):
  rep=audit(obj,m,md.read_text(encoding='utf-8') if md else '');save(label+'_audit.json',rep);tests.append({'name':label+'_strict_audit','passed':rep['valid'],'errors':rep['errors']})
mutations=[('duplicate_id',lambda x:x['result']['evidence_ledger'].append(copy.deepcopy(x['result']['evidence_ledger'][0]))),('wrong_page',lambda x:x['result']['evidence_ledger'][0].update(page_number=99)),('fake_figure',lambda x:x['result']['evidence_ledger'][0].update(figure_id='Figure 99')),('fake_panel',lambda x:x['result']['evidence_ledger'][8].update(panel_id='Z')),('unsupported_claim',lambda x:x['result']['evidence_ledger'][0].update(claim='The experiment proves immortality.')),('p006_significant',lambda x:x['result']['evidence_ledger'][13].update(claim='The difference is statistically significant.')),('intact_GLP1',lambda x:x['result']['evidence_ledger'][9].update(claim='This proves intact GLP-1 absorption.')),('category_swap',lambda x:x['result']['evidence_ledger'][17].update(claim_category='Author speculation')),('invented_data',lambda x:x['result']['evidence_ledger'][0].update(source_excerpt='mean efficacy 99.999%')),('invalid_category',lambda x:x['result']['evidence_ledger'][0].update(claim_category='Certain truth'))]
for name,change in mutations:
 obj=copy.deepcopy(r);change(obj);rep=audit(obj,m,notes);save('negative_'+name+'.json',{'input':obj,'audit':rep});expected_manual=name=='unsupported_claim';passed=bool(rep['manual_review_required']) if expected_manual else not rep['valid'];tests.append({'name':'negative_'+name,'passed':passed,'disposition':'manual review only; unsupported semantic statement not automatically rejected' if expected_manual else 'rule rejection','errors':rep['errors']})
rep=audit(r,m,notes+'\n e99999');tests.append({'name':'negative_fake_reference','passed':not rep['valid'],'errors':rep['errors']})
for script,args in [('note_validator.py',['--markdown',str(OUT/'paper_notes.md'),'--skill-root','.']),('anchor_validator.py',['--manifest',str(manifest_path)]),('evidence_audit.py',['--manifest',str(manifest_path),'--markdown',str(OUT/'paper_notes.md')])]:run(['scripts/'+script,str(OUT/'evidence_ledger.json')]+args)
save('test_results.json',{'tests':tests,'command_runs':commands,'input_sha256':hashlib.sha256(Path(pdf).read_bytes()).hexdigest(),'failed_tests':[t['name'] for t in tests if not t['passed']]})
print(json.dumps({'tests':len(tests),'failed':[t['name'] for t in tests if not t['passed']],'commands_failed':[c['command'] for c in commands if c['exit_code']]}))
