"""Make scoped fourth-round corrections to the preserved third-round artifacts."""
import json, shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1]; src=root/'out/third-round-review'; dst=root/'out/fourth-round-stabilization'; dst.mkdir(exist_ok=True)
r=json.loads((src/'evidence_ledger.json').read_text(encoding='utf-8')); notes=(src/'paper_notes.md').read_text(encoding='utf-8')
ev={x['evidence_id']:x for x in r['result']['evidence_ledger']}
ev['e09']['claim']='Results正文报告：RRL helix、Penetramax、PN159 spent media使TEER降低超过50%；该句是作者Results文字报告，不代表Panel B每个时间点均超过50%。'
ev['e09']['visual_observation']='Panel B图像中Penetramax在60/120分钟柱约为-40%（目测近似，未数字化）；这是独立图像观察，需与正文文字报告分开记录。'
ev['e09']['visual_verification_status']='partial'
ev['e09']['visual_evidence']={'page_number':5,'figure_id':'Figure 2','panel_id':'B','image_file':str(dst/'images'/'page5.png'),'scope':'Panel B visually inspected; approximate only, no digitization.'}
ev['e12']['claim']='Results报告：换为新鲜DMEM后CPP处理组TEER在24小时回到初始水平；EDTA组在24小时观察期内未恢复至初始TEER水平。'
ev['e12']['interpretation_boundary']='原文称EDTA处理导致 irreversible damage；实验观察窗止于24小时，本笔记不据此推断永久性损伤。'
ev['e12']['visual_verification_status']='partial'
ev['e12']['visual_evidence']={'page_number':5,'figure_id':'Figure 2','panel_id':'E','image_file':str(dst/'images'/'page5.png'),'scope':'24-hour endpoint visible; no inference beyond observation period.'}
ev['e31']['claim']='PDF第3页Results小标题可见PN149，紧接正文、Figure 1标签及图注使用PN159；页面图像确认PN149不是文本提取乱码，但无法确定是排版错误还是命名不一致。'
ev['e31']['visual_verification_status']='verified'
ev['e31']['visual_evidence']={'page_number':3,'printed_page_number':'717','image_file':str(dst/'images'/'gelli-page3.png'),'scope':'Visible heading reads PN149; adjacent body and Figure 1 identify PN159.'}
notes=notes.replace('Sb RRL helix、Sb Penetramax 与 Sb PN159 的 spent media 使 TEER 降低超过 50%，Sb Shuffle 未降低 TEER（Directly reported，e09）。','Results 正文报告 Sb RRL helix、Sb Penetramax 与 Sb PN159 的 spent media 使 TEER 降低超过50%，Sb Shuffle未降低TEER（e09，Directly reported）。这是正文报告；Panel B另显示Penetramax在60/120分钟约为-40%（目测近似、未数字化），不能混作正文逐时间点结论。')
notes=notes.replace('换液后，CPP 处理组 TEER 在 24 h 回到初始水平；EDTA 对照导致持续降低（Directly reported，e12）。','换液后CPP处理组TEER在24 h回到初始水平；EDTA组在24 h观察期内未恢复到初始水平（e12）。原文称irreversible damage，但不据24小时观察推断永久性损伤。')
notes=notes.replace('### Engineering and growth\n','### Engineering and growth\n\n原文小标题写PN149，紧接正文和Figure 1写PN159。PDF第3页图像确认标题印刷为PN149，因此不是文本提取乱码；现有证据无法区分排版错误与命名不一致，暂保留并待人工核对（e31）。\n')
notes=notes.replace('Printed Papp table now visually checked; see third-round addendum','图像核验：第三轮已读取Panel D印刷表格；未重算统计。')
notes+='\n\n## 当前视觉核验状态\n\nFigure 2 A–E均检查了PDF第5页原图及panel裁切图；A、D为verified，B、C、E为partial（误差线/曲线可见，数值未数字化）。第三轮的not_performed仅是历史状态，当前状态见visual_review.json。\n\n## Evidence分类一致性\n\n| Evidence ID | claim_category |\n|---|---|\n'
for x in r['result']['evidence_ledger']: notes+=f"| {x['evidence_id']} | {x.get('claim_category','not specified')} |\n"
r['quality_control']['conflicts']=['e09: Results prose reports >50%; Figure 2B visually shows Penetramax around -40% at 60/120 min; kept as separate observations.','e31: PDF heading visibly says PN149 while adjacent body/Figure 1 say PN159; cause undetermined.']
r['runtime']['manual_review_required']=['Confirm PN149/PN159 using publisher correction or author/source version.','Review Figure 2B prose/image discrepancy; graph coordinates not digitized.']
(dst/'evidence_ledger.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');(dst/'paper_notes.md').write_text(notes,encoding='utf-8')
for source,target in [(src/'visual_review.json',dst/'visual_review.json'),(dst/'images'/'gelli-page3.png',dst/'images'/'gelli-page3.png'),(dst/'images'/'gelli-page4.png',dst/'images'/'gelli-page4.png')]:
 if source.is_file() and source.resolve()!=target.resolve():target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
print(json.dumps({'records':len(ev),'output':str(dst)}))
