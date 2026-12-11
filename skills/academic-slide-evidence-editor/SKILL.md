---
name: academic-slide-evidence-editor
description: Create or revise academic PPTX talks from actual papers and supplied templates, with editable objects, claim-level evidence, speaker notes, and rendered page review. Use for scientific presentation generation and editing.
---

# Academic slide evidence editor — v2

Resolve helper paths relative to this file (`/skills/weekly-skill` at evaluation). The task's actual requirements take precedence over examples and helper schemas. Deliver the requested talk and original result contract; helpers are optional accelerators, never a reason to drop required features.

## 1. Choose the right route in the first few minutes

Read `/input/case.json`, `task.md`, and `environment/resources.yaml`; locate all actual inputs. Record exact case_id, output_contract (including nested fields and types), audience, speaking time, page count/order, language, supplied template and source deck. Work in `/app/work`, save actual deliverables in `/app/output`. Never infer science from filenames or subject labels.

- **Create:** derive an argument from the actual paper and build into the supplied template.
- **Edit:** preserve the starting deck and untouched objects. A small wording change should not trigger a whole-deck rebuild. `scripts/local_edit.py` safely edits a unique exact XML text run by displayed slide position; see its usage. For paragraphs or coordinated figure/note changes use native editing and retain before/after versions.
- **Adapt template:** inspect source objects and target layouts, retain scientific content, then use native migration only where needed. Read `references/workflow.md` for limitations of importing complex objects.

Inspect the actual template and starting deck with `scripts/decktool.py inspect FILE --out inventory.json`. Render their existing slides if present: sample pages can carry design elements absent from the master. Inspect both sample pages and layouts before removing samples. If design depends on sample-page objects, preserve/import the relevant exemplar and deliberately replace its sample content. Do not keep irrelevant example text. Use all-master layout indexes and real placeholder IDs from inventory.

Check available Python, python-pptx, renderer and fonts before installing. Keep supplied environment versions. Do not spend the runtime rebuilding a toolchain. Save a usable draft by about 450 seconds of the 900-second budget; reserve at least 200 seconds for actual rendering, repairs and output checks. If a helper does not fit a case, use the environment's native tools directly.

## 2. Read sources and plan a scientific argument

Read actual paper sections, results, captions and limitations. `pdftotext -layout` is adequate for text PDFs. Optional `scripts/paper_assets.py paper.pdf --out /app/work/paper` saves page-addressed text and flags pages needing OCR review; it requires PyMuPDF. To extract a real panel, first inspect its page, then run `paper_assets.py paper.pdf --page 5 --box 0.1 0.2 0.9 0.7 --out /app/work/fig2`. Coordinates are normalized x0,y0,x1,y1. This is a source crop, not a redraw. Keep axes, legend, scale bar and panel labels; record caption and crop. OCR must be compared visually for numbers and symbols.

Read `references/narrative-review.md` for scientific and narrative decisions. Make a concise page plan: role, supported takeaway, visual evidence, source record, layout, speaking seconds and transition. Read the titles in order: they should explain the research question, design, decisive result and limits. Match exact required structure and count. For an existing talk, preserve mandatory claims and map source slides to final slides. Avoid a generic paper-summary deck.

Each claim, number and figure needs a specific source record: file, PDF page or data-cell locator, section/figure/panel, short verified excerpt, units/denominator and uncertainty where relevant. Preserve significance qualifiers, negative results and scope. Never fabricate data, citations, panels or raw values from a raster. Use original raster figures when data are absent, with editable captions; native charts must use actual data. Navigation pages can state why no scientific source is needed.

## 3. Build editable pages with disciplined hierarchy

For the supplied builder, read `references/plan-interface.md` and write plan.json. Run `scripts/decktool.py build plan.json --out /app/output/talk.pptx`. Other native authoring is allowed when required features exceed this builder. Preserve the real theme/master/layout and required logos/footer. Capture the actual template's typography and design, not a guessed brand palette.

Use a meaningful headline, one dominant evidence region and a brief interpretation. As starting limits, aim for 2–4 short points rather than paragraphs; dense explanations belong in notes. Figure-heavy pages can devote most space to readable scientific evidence. Avoid arbitrary decorative graphics. Preserve readable axis labels, units and symbols. Reallocate content before shrinking fonts; exact template rules win. Avoid filling every page with the same bullet layout, but do not force variety at the expense of clarity.

For every page put real speaking notes into the PPTX: what the audience should notice, how the evidence supports the claim, its caveat and the transition. Include compact visible citations and full locators in notes/evidence.json. Keep intermediate plan, input hashes and actual change records. The builder saves evidence after each successful page so partial output remains reviewable.

## 4. Render early, inspect, then repair

Run `scripts/decktool.py audit talk.pptx --plan plan.json --out structural-audit.json`. It detects structural errors and estimated fit risks; it does not certify appearance or scientific truth. Render an early draft with `scripts/decktool.py render talk.pptx --dir /app/output/preview`, or the organizer's available renderer. Keep real commands and errors. The helper uses LibreOffice then Poppler or optional PyMuPDF for PNGs. No renderer means honest partial delivery, never substitute a fabricated screenshot.

Run `scripts/contact_sheet.py /app/output/preview/render-log.json --out /app/work/sheets` for numbered grids from the current render only. View every page; zoom dense plots and tables. Check actual line wrapping, glyph substitution, clipping, empty sample placeholders, cropped legends, footer collision and inconsistent styles. Fix the content/layout, rerender, and inspect affected pages again. A successful ZIP check or file extension is not a visual test.

Compare every scientific page against the real source, especially decimals, units, comparator direction, denominator and caption/panel alignment. Make page-review.json describing actual observations, edits and unresolved issues. Mark unavailable checks not_performed. Do not invent favorable review records.

## 5. Finish with the original case contract

Retain the requested editable file, real previews, source mapping, notes, source-slide mapping for edits, hashes and change log. Write result.json with every original output_contract field and exact case_id. Verify each declared path exists, JSON types match, page count/order are correct and required preview pages match the final deck. Keep the useful partial deck if an input or tool fails, distinguishing missing input, unverifiable science and execution failure.

If using the helper plan, run `scripts/evidence_gate.py plan.json --output-dir /app/output`. Its report is an additional mechanical check; adapt filenames/checks to explicit case requirements rather than replacing the contract. Source existence does not establish source truth. Complete status requires actual mandatory deliverables and checks, not merely a clean helper exit.

For missing figures, preserve verified text/table evidence and explain the missing input. For unavailable fonts, record substitution and rerender. For unsupported equations/charts, preserve native originals or use available native APIs; never silently flatten an entire deck. Follow the task's permitted uncertainty conventions.
