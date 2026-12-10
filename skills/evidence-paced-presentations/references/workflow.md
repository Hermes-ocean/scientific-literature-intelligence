# Interface, dependencies and failure recovery (v1.0)

This skill supplies organization rules plus optional transparent helpers, not prewritten case answers. It is for existing research-to-presentation work, not literature review, scientific writing or generating new research graphics/data. It works offline with local input. Runtime scientific data never needs an external service.

## Tool choices

Read environment/resources.yaml first. Python helpers require Python >=3.10. `audit.py` needs only the standard library. `deck.py` needs `python-pptx>=1.0,<2`; use the installed version first. If unavailable and network/install is allowed: `python -m pip install 'python-pptx>=1.0,<2'`. Record actual version. Do not require installation if an existing presentation library can do the job. Suggested optional tools: PyMuPDF or pdftotext for PDF extraction, pdftoppm for rendering, LibreOffice for PPTX->PDF, fc-list for fonts. No Office renderer is bundled or claimed installed.

## Commands and plan schema

Resolve `SKILL_DIR` from this SKILL.md location, not the current directory.

```sh
python "$SKILL_DIR/scripts/deck.py" inspect /input/template.pptx > /app/work/template-inventory.json
python "$SKILL_DIR/scripts/deck.py" inspect /input/starting.pptx > /app/work/starting-inventory.json
python "$SKILL_DIR/scripts/deck.py" build /app/work/plan.json /app/output/talk.pptx
python "$SKILL_DIR/scripts/render.py" /app/output/talk.pptx --outdir /app/output/rendered
python "$SKILL_DIR/scripts/audit.py" /app/work/plan.json --deck /app/output/talk.pptx --out /app/output/audit.json
```

An intentionally **synthetic interface example**, not an official case or scientific claim:

```json
{
  "case_id": "demo-only",
  "mode": "create",
  "template": "/input/actual-template.pptx",
  "expected_main_slides": 1,
  "expected_total_slides": 1,
  "talk_seconds": 60,
  "qa_seconds": 0,
  "buffer_seconds": 5,
  "sources": [{"id":"S1","path":"/input/demo.txt"}],
  "evidence": [{"id":"E1","source_id":"S1","locator":"paragraph 1","support":"A synthetic example reports 10 observations.","strength":"direct"}],
  "slides": [{
    "layout": 1,
    "claim": "The example describes ten observations",
    "role": "result",
    "seconds": 50,
    "backup": false,
    "claims": [{"text":"The example describes ten observations","evidence_ids":["E1"]}],
    "notes": "Point to the sample size. This is a synthetic interface demonstration, not a formal evaluation result.",
    "title": "The example describes ten observations",
    "body": "Synthetic example only\nSample size: 10",
    "body_placeholder": 1,
    "textboxes": [{"text":"Example, paragraph 1","box":[0.5,6.8,11,0.3],"size":11}]
  }]
}
```

Replace every example path/value with actual input. The example coordinates assume a sufficiently large layout; inspect dimensions and change them. The builder does not infer sources, count choices, scientific claims, placements, or suitable template layout.

`mode=create` uses a **required actual template**, removes its example slides, retains its masters/layouts/theme and adds the planned slides. Never use this mode to adapt an existing deck. `mode=adapt` uses `starting_deck`, retains all slides by default, and each plan slide needs `source_slide` (1-based). If explicitly authorized to remove/reorder slides, provide `slide_order` as a complete list of original 1-based slide numbers to retain in desired order. Every retained slide must have a plan entry in that order. Slide_order is a destructive selection on a copy and must be recorded in the change log. Hidden slides and backups also need an explicit count decision.

`layout` is a zero-based global layout index from the inspection output, not a guessed constant. `body_placeholder` is the actual placeholder idx, not shape position. For existing slides use `replacements`: `[{"shape_id": 7, "text":"revised text"}]`. Unmentioned shapes and their formatting are retained. Existing notes can be retained only if still correct; otherwise provide new notes explicitly. Replacement fills preserve first-run styling, but complex mixed-format text needs case-specific editing and rendered inspection.

Optional `images` entries: `{"path":"/app/work/fig2b.png","box":[x,y,w,h]}` in inches; images fit the box without stretching. Optional `textboxes` entries have `text, box, size` and optional `font, color` (hex). New text boxes use template font inheritance unless a font is specified; new colors should be derived from the template. For complex tables/native charts/shape groups, write a case-specific script using the installed library rather than forcing this minimal helper. Preserve native objects where required.

Expected example output is an editable `talk.pptx` with one synthetic slide and notes. The builder generates no PDF and does **not** set successful render status. Audit returns `structural_pass` only if source/evidence links, notes, counts, timing and basic PPTX structure are consistent. It expressly leaves semantic correctness and rendered appearance to the Agent.

## Failure classification and action

| Condition | Recovery and truthful output |
| --- | --- |
| Source absent | Identify missing path; do not replace it with remembered facts; save partial plan and uncertainty. |
| PDF image-only or broken text | Render relevant pages and OCR, verify key figures/numbers visually; mark illegible values. |
| Figure missing/blurred | Re-extract from actual PDF at higher resolution; if still unusable use supported editable table/description and disclose loss. |
| Required template absent | Report missing input. A generic deck is a disclosed provisional fallback, never template compliance. |
| Starting deck supplied | Adapt that deck; retain objects/required slides and audit actual changes. |
| Time versus count conflict | Obey frozen constraints; shorten narration/content and merge ideas; explicitly record any irreconcilable requirement. |
| Font unavailable | Use installed compatible font, record substitution and inspect equations/line wraps; do not claim exact font compliance. |
| Formula corrupted | Repair symbols/subscripts from source; keep editable equation/text companion; disclose raster-only limitation. |
| Renderer unavailable/fails | Try one installed alternative; keep editable deck and error log; status partial with previews unverified. |
| Dependency unavailable | Use available tool; otherwise save structured content/notes and classify artifact-generation failure. |
| Budget nearly exhausted | Save current deck, result, evidence and known issues immediately; prefer an honest partial artifact to losing all work. |

## Reuse and verification

No bundled case data, formal answers, fake scores or gold standards. Helper scripts are original, MIT-licensed; see LICENSE. Retain source licenses/copyright attribution for actual figures and templates; do not publish private runtime inputs. For maintenance, rerun synthetic smoke tests after helper edits and use actual renderer QA for each generated deck. Cross-case quality/efficiency benefit is measured by the organizer's baseline/Skill runs under matched conditions. Report only actual measurements (elapsed time, repair count, claim coverage); a high audit score is not a scientific-quality or benchmark score.
