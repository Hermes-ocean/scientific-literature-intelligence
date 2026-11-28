"""Reproduce the second-round local review artifacts from the preserved first run."""
import json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
old=ROOT/'out/end-to-end-gelli-2026-11-28'
dest=ROOT/'out/end-to-end-gelli-review-2026-11-28'
dest.mkdir(exist_ok=True)
r=json.loads((old/'evidence_ledger.json').read_text(encoding='utf-8'))
notes=(old/'paper_notes.md').read_text(encoding='utf-8')
ev=r['result']['evidence_ledger']; byid={e['evidence_id']:e for e in ev}
byid['e18']['claim_category']='Author interpretation'
byid['e14']['evidence_relation']='directly_supports'
byid['e11']['claim_category']='Unable to determine'
byid['e11']['claim']='Figure 2D is the caption-reported Papp A–B readout; per-group plotted values remain undetermined without image review.'
# Exact source spans replace paraphrased/elliptical excerpts. No inferred paragraph IDs.
manifest_path=ROOT/'out/pdf-regression/Gelli 等 - 2025 - Enhancing intestinal absorption of a macromolecule through engineered probiotic yeast in the murine.manifest.json'
m=json.loads(manifest_path.read_text(encoding='utf-8'))
lines=(ROOT/m['normalised_text']).read_text(encoding='utf-8').splitlines()
def add(eid,claim,start,end,section,category='Directly reported',figure=None,panel=None):
 page=1
 for line in lines[:start]:
  match=re.fullmatch(r'\[\[PDF_PAGE:(\d+)\]\]',line)
  if match: page=int(match.group(1))
 e=dict(byid['e07']);e.update(evidence_id=eid,claim_id='c'+eid[1:],claim=claim,claim_category=category,normalized_line_start=start,normalized_line_end=end,page_number=page,printed_page_number=None,section=section,subsection=None,figure_id=figure,panel_id=panel,evidence_relation='directly_supports' if category=='Directly reported' else 'contextualizes',evidence_type='source_text',verification_status='verified')
 ev.append(e);byid[eid]=e
add('e21','Growth is tracked at OD600 for 36 h; growth-rate/defect calculations compare engineered strains with Sb empty.',772,795,'METHOD DETAILS')
add('e22','Caco-2 medium contains 10% FBS and 1% penicillin-streptomycin; cultures are maintained at 37°C and 5% CO2.',735,738,'EXPERIMENTAL MODEL AND STUDY PARTICIPANT DETAILS')
add('e23','TEER uses 21-day Caco-2 inserts; spent media replace apical medium and resistance is followed for 2 h.',803,811,'METHOD DETAILS',figure='Figure 2',panel='B')
add('e24','FITC-dextran assay uses FD-4 at 1 mg/ml for 2 h at 37°C; basolateral samples are quantified by fluorescence against standards.',812,823,'METHOD DETAILS',figure='Figure 2',panel='C,D')
add('e25','Recovery assay treats for 2 h then replaces apical medium and follows TEER for up to 24 h.',829,835,'METHOD DETAILS',figure='Figure 2',panel='E')
add('e26','Mouse studies use six-week-old male C57BL/6NTac mice; weight-based randomization, blinding and antibiotic-treated conditions are reported.',739,750,'EXPERIMENTAL MODEL AND STUDY PARTICIPANT DETAILS')
add('e27','Five-day study includes Sb RRL helix, Sb Penetramax, Sb PN159, Sb empty and PBS controls; colonization and circulating FITC-dextran are measured.',239,255,'Results',figure='Figure 3',panel='A,B,C')
add('e28','Figure 4 caption reports n=6 PBS and n=12 Sb empty and Sb PN159 mice; readouts include colonization, FITC-dextran, lipocalin-2 and weight.',319,323,'Results',figure='Figure 4',panel='A,B,C,D,E,F')
add('e29','Caption reports Figure 2 means+SEM, n=3 for spent-media samples and n=2 for EDTA treatment; ANOVA followed by Dunnett comparison is described.',218,224,'Results',figure='Figure 2',panel='B,C,D,E')
add('e30','Combined TEER recovery and tracer transport are consistent with a reversible barrier effect under this assay, but do not establish intact therapeutic-peptide delivery.',232,238,'Results','Reasonable interpretation','Figure 2','E')
add('e31','The source heading at line 152 says PN149, whereas the adjoining text says PN159; identity of this discrepancy requires source-image review.',152,172,'Results','Unable to determine')
for e in ev:
 e['source_file']=m['input_file']
 start=e['normalized_line_start'];end=e['normalized_line_end']
 e['source_excerpt']=lines[start-1].strip()[:250]
 e['verification_scope']='normalized source text inspected; no image/pixel validation'
 e['visual_verification_status']='not_performed'
notes=notes.replace('（directly reported','（Directly reported').replace('（author interpretation','（Author interpretation').replace('（author speculation','（Author speculation')
notes=notes.replace('原文摘取没有提供每组具体数值','Unable to determine：未视觉核验每组图示数值').replace('图注 n=3','图注 n=3（指图注报告，不代表独立核验误差线）')
notes=notes.replace('合理解释是：','Reasonable interpretation（e30）：')
notes=notes.replace('每个结论的页码','分类表是本轮 Markdown 与 JSON 的统一分类声明。每个结论的页码')
notes+='''

## Methods — conditions and groups added in review

| 方法 | 原文条件、处理/对照和读出 | 证据 |
|---|---|---|
| 菌株构建 | 四种 CPP；单/双整合；RRL helix 仅获得单整合。整合 PCR 与测序用于构建确认；不能直接证明实际分泌量 | e05 |
| Growth | OD600，36 h；以 Sb empty 计算相对生长缺陷。结果与生长方法分别引用 | e21、e06 |
| Caco-2 培养 | DMEM、10% FBS、1% penicillin-streptomycin，37°C、5% CO2 | e22 |
| TEER | 分化 21 天；apical 换为 spent media；观察至 2 h。比较 CPP strains 和 Sb empty；屏障电阻读出 | e23、e09 |
| FITC-dextran | FD-4 1 mg/ml，37°C、2 h；spent media、EDTA、DMEM；basolateral 荧光、标准曲线、Papp | e24、e08 |
| Recovery | 处理 2 h 后换 fresh DMEM，跟踪至 24 h；Results 给出 EDTA 10 mM 对照 | e25、e12 |
| 小鼠 | 6 周龄雄性 C57BL/6NTac；按体重随机、实验者盲法、抗生素处理模型；5 天组为 RRL helix/Penetramax/PN159、Sb empty、PBS | e26、e27 |
| 10 天组 | PN159、Sb empty、PBS；图注 PBS n=6，两个菌株组各 n=12；监测定植、血浆示踪物、Lipocalin-2、体重 | e15、e28 |
| 体内读出 | FD-4 给药后 4 h 取血，荧光评估示踪物吸收；不是治疗性肽完整性测定 | e13 |

## Figure 2 — verification scope and missing information

A–E 已逐 Panel 核对图注与 Results 正文。A 是流程；B 是 TEER；C 是 basolateral tracer concentration；D 是 Papp；E 是恢复曲线。图注报告样本量、均值+SEM及 ANOVA/Dunnett 方法（e29），并未在本轮独立核验图内每个误差线和星号。所有 Panel 的视觉核验状态为 **not_performed**：当前环境未发现 fitz / pypdfium2 图像渲染包。本轮仅完成文本阅读。

Not reported：在已审阅正文与图注中未发现每次实验中实际分泌 CPP 的定量浓度。Unable to determine：柱形高度、逐组精确 Papp、逐比较显著性星号以及图像才包含的信息。不能据未提取到数值判断原文未报告数值。原文 Results 标题抽取为 PN149，与正文 PN159 不一致，保留为待视觉核对的源文/抽取冲突（e31）。

## Scope of conclusions

P=0.06 为非显著信号；TEER 是电阻读出，不能直接等同完整药物运输；FITC-dextran 荧光不能证明 GLP-1 或 Exendin-4 的完整吸收。短期体重/Lipocalin-2 等 readout 不建立总体或长期安全性。CPP 特异性归因属于作者解释（e18），增加局部 CPP 浓度解释属于作者推测（e19）；均未标记为机制已被直接证明。

## Evidence ID / claim_category consistency

| Evidence ID | claim_category | Claim |
|---|---|---|
'''
for e in ev: notes+=f"| {e['evidence_id']} | {e['claim_category']} | {e['claim']} |\n"
r['quality_control']['anchor_validation']='pending second-round validation'
r['runtime']['status']='partial'
r['runtime']['manual_review_required'].append('PN149 vs PN159 extracted heading discrepancy; visual Figure 2 review remains pending.')
(dest/'paper_notes.md').write_text(notes,encoding='utf-8')
(dest/'evidence_ledger.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
schema_path=ROOT/'templates/result.schema.json'
schema=json.loads(schema_path.read_text(encoding='utf-8'))
schema['$defs']['evidence']['properties']['claim_category']={'enum':['Directly reported','Reasonable interpretation','Author interpretation','Author speculation','Not reported','Unable to determine']}
# Optional to preserve compatibility with original uncategorized records.
schema_path.write_text(json.dumps(schema,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'output':str(dest),'evidence_count':len(ev),'e18_category':byid['e18']['claim_category']}))
