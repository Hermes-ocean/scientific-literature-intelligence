---
name: academic-slide-evidence-editor
description: Adapt scientific papers or an existing academic presentation to a supplied PowerPoint template, preserving editable objects, real master/layout inheritance, page-level source evidence, and checked rendered deliverables.
---

# Evidence-linked academic slides

The output is a talk someone can present and revise. Work from the actual research materials. Resolve SKILL to the directory containing this file. In the contest shell set `export SKILL=/skills/weekly-skill`. Use the case filenames in place of illustrative paths.

## Choose the route on the first read

- For a new talk, read every source and identify the result that answers the question. Plan backward from that result. Read the titles alone in order. A listener should understand the question, decisive comparison, scope and limitation. Replace topic labels like “Results 2” with a defensible finding unless titles are fixed.
- For a targeted revision, preserve the starting package and edit in place on a copy. Use the last section for exact edits. Compare changed parts, notes and scientific objects with the input. A full rebuild can discard protected material.
- For template migration, map each starting slide to its destination and identify protected objects before building. When switching aspect ratios check pictures, groups and native charts individually. Keep the source's scientific meaning even when reducing density. Explicitly resolve disagreements with the paper in a change record.
- For each case, extract the actual required fields and filenames from case.json first. Set up the matching result.json early. The helper reports supplement the required schema. Update all paths, evidence and status after the final repair.

## Build around the original evidence

Prefer an original source asset when its caption, panel and version agree with the paper. When the PDF is the only source, inspect the rendered page, then use the following example with measured fractions from the top left. The arguments after the one-based page are left, top, right and bottom. Use 0 0 1 1 to inspect the whole page first.

```sh
python "$SKILL/scripts/proof.py" crop /input/paper.pdf 4 0.08 0.14 0.94 0.57 /app/work/panel.png
```

Check the PNG against the caption and include the crop JSON fields in the matching sources record along with figure, claim and conditions. Keep labels, scales, uncertainties and legends. Where permitted write a separate speaker script directly from final notes, preserving page numbers, pacing and transitions. Keep the structured evidence in evidence.json and concise locators in notes.

After the last export run the following check alongside visual review. Correct mismatches or record the specific extraction issue. If only PNG previews are available, compare those directly and explain the PDF limitation.

```sh
python "$SKILL/scripts/proof.py" compare /app/output/talk.pptx /app/output/preview/talk.pdf /app/output/text-review.json
```

## Start with the contract and save early

1. Read `/input/case.json`, the actual task.md, and `environment/resources.yaml` wherever provided. List referenced files. Preserve the exact `case_id` and every original `output_contract` field, including nested structure and required types. Case requirements outrank the defaults below. Work in `/app/work`; deliver under `/app/output`.
2. Identify: create versus edit/migrate, source deck, target template, source papers/data, audience, language, duration, exact slide count/order, protected content, required notes and output filenames. Do not substitute an unrelated deck or infer scientific facts from filenames/domain labels.
3. Inspect available software before installing anything: `python -c 'import pptx'`, `which soffice libreoffice pdftotext pdftoppm fc-match`. Use provided office-renderer commands if available. Dependencies are in `requirements.txt`; install only missing packages when permitted. Read [the workflow](references/workflow.md) for evidence extraction and repair priorities.
4. Run `python $SKILL/scripts/decktool.py inspect TARGET.pptx --out /app/work/template.json`. If editing, also inspect the starting deck. This records **all** masters, layouts, placeholder IDs, shape geometry, slide text, notes and SHA-256. Choose layouts by inspected role and geometry, never assume layout 1 or placeholder 1 is the body.
5. Write a short plan and an honest provisional result.json using the original contract; mark unfinished fields/status partial. Spend roughly 15% of time reading/planning, 50% building, 25% rendering/repair, 10% packaging. Total platform budget is 900 seconds/64 model requests. Save a first usable deck within the first half; don't exhaust the budget installing tools or producing elaborate prose.

## Establish the scientific and page plan

When pypdf is available, run `python $SKILL/scripts/paper_evidence.py index /input/paper.pdf /app/work/paper-pages.json` for each actual source. Read the extracted pages with their page numbers; inspect original figures and captions visually. Blank/sparse pages need OCR or direct inspection. Before final delivery run `python $SKILL/scripts/paper_evidence.py verify /app/work/plan.json /app/output/source-check.json`. Correct invalid pages and missing files. Resolve unmatched excerpts against the actual page image: PDF reading order and OCR can break literal matches. A text match proves occurrence only, not scientific support. Preserve unresolved uncertainties honestly; never rewrite source excerpts merely to make a check pass. If pypdf is unavailable use the provided PDF extraction tool with page delimiters and perform the same comparisons manually.

Read [scientific-story.md](references/scientific-story.md) for the claim ledger, page allocation, scientific figure handling and speaker-note method. Use it to decide the content before coding the deck. The goal is a coherent, audience-appropriate scientific argument with readable decisive evidence; filling a template alone is insufficient.

Read the **whole** paper: abstract, methods, results, figures/captions, limitations and supplements if relevant. Use `pdftotext -layout`; render pages or OCR when text is absent or reading order fails. Check numbers against their actual table/caption/context, not abstract shorthand. Never fabricate missing values, panels, significance, error bars or participant counts.

Create `/app/work/plan.json` following [the plan interface](references/plan-interface.md). It is an intermediate, not a replacement for the actual deck. Each page needs a distinct claim, purpose in the argument, selected target layout, readable evidence, source locator and speaking notes. Separate reported results from interpretation and limitations. Match the requested duration and count; do not impose an arbitrary outline. For a typical talk cover research gap → question → method → decisive evidence → interpretation → limitations → conclusion, while following any supplied order.

Select the argument before writing bullets: identify the research gap, what this study contributes beyond prior work, the decisive comparison, its conditions and the strongest limitation. Allocate the limited slides to these claims. Use the audience's language and assumed background. For every quantitative comparison retain direction, units, denominator, baseline and uncertainty; distinguish absolute percentage points from relative changes. Avoid causal verbs for observational evidence and preserve null/negative findings that change the conclusion. Page titles should express supported claims, with enough qualification to avoid overstating the evidence. A schematic must be labelled as a schematic; a cited prior result must remain attributed to its actual study.

Run `python $SKILL/scripts/check_plan.py /app/work/plan.json --out /app/work/plan-check.json` before building. Repair missing evidence/assets and count mismatches; inspect warnings. This is a coverage check, not truth verification. Add optional per-page `seconds` and plan `duration_seconds` to expose timing overruns. Keep an evidence ledger at claim level, including multiple sources when a page combines findings. After the deck is built ensure every imported slide has a complete source map too.

Every factual claim, numerical cell, figure and scientific conclusion must have a source record with source file, PDF page (1-based), printed page if different, section/figure/table/panel, and a short exact excerpt or data locator. Title-only navigation pages can have an empty source list with a reason. Retain units, denominators, group definitions, uncertainty intervals and qualification. Figure captions must identify original figure/panel and any crop/redraw. Visible compact citations belong on the page; full locators and qualifications belong in notes and evidence.json. The supplied toolkit copies these records but does **not** verify their truth: perform the source comparison yourself.

For migration, inventory every original slide and object. Preserve scientific coverage, existing data and required order. Record a source-slide → final-slide map including any intentional merge, split or omission. Native charts, tables, text and equations must remain editable when present; do not flatten a whole slide into a picture. For complex objects use the `import_slide` mode, then adjust them in the resulting file; read its limitations in the interface. Read the original slide and paper before rewriting.

## Apply the actual template

Build with `python $SKILL/scripts/decktool.py build /app/work/plan.json --out /app/output/talk.pptx`. It opens the supplied template, uses its layouts/masters/themes and writes into native placeholders. It does not recreate the theme in a blank presentation. Keep `template.json`, generated `evidence.json` and `build-log.json` as review records. Inspect the output again to confirm each slide's layout and master, not just a matching color scheme.

Defaults are secondary to explicit template/task rules: use template fonts and theme colors; inherit sizes where readable. Set a consistent explicit type scale only if required (typically title 28–36 pt, body 20–24 pt, source captions 11–14 pt). Never silently force long content into unreadable type. Shorten faithfully, move explanatory detail to notes, reallocate space or split only when the slide-count constraint allows. The builder's overflow estimates are warnings, not a fit certificate. Preserve CJK/Latin font pairing and check actual availability with font discovery. Record substitutions with the reason and re-render all affected pages.

Use the supplied title/content/figure layouts where suitable. Missing placeholders: use native editable shapes aligned to a measured layout container and log the fallback. Do not cover logos, footer, page numbering or slide-master design. Image mode is **contain**: preserve aspect ratio and all axes/legends. Crop only deliberate whitespace or a clearly identified panel, using the original high-resolution source; keep panel labels, scales and error bars. Caption the crop. For multi-panel evidence, prefer fewer readable panels over shrinking the full paper page. Data-derived charts require actual data provenance and should be native editable charts; do not estimate values from a raster image unless explicitly requested and labelled as approximate.

## Validate and repair the complete deck

1. Run `python $SKILL/scripts/decktool.py audit /app/output/talk.pptx --plan /app/work/plan.json --out /app/output/structural-audit.json`. It checks package relationships, slide count, bounds, notes, missing image sources, approximate text fit, template master identity and layout relationships. Resolve severe findings; explain justified exceptions individually. It cannot judge scientific correctness or actual rendered text fit.
2. Export real pages using `python $SKILL/scripts/decktool.py render /app/output/talk.pptx --dir /app/output/preview` or the environment's actual renderer. Check its exit status and `render-log.json`. It creates PDF and, with pdftoppm, PNGs. If that renderer fails, try one available alternative (provided renderer or LibreOffice); do not rename a file to .pdf or claim a fake screenshot is a render.
3. Open the real preview for **every** slide, including middle and final pages. Inspect clipping, line breaks, character substitution, chart/legend readability, formula glyphs, footer collision, margins, figure references and style drift. Compare source and exported counts. Review in batches/contact sheets if useful, but zoom dense pages individually. If no visual tool is available, report that visual review was not performed. Structural pass alone is insufficient.
4. Compare each scientific statement/figure with its locator and verify the argument fits the audience and speaking time. Notes need a speaking explanation, transition, source and caveat; they must not merely repeat the title. Resolve misleading causality or generalization. Re-run audit/render after the last edit. Record actual changes, per-page findings and remaining deviations in `/app/output/page-review.json`.
5. Save `/app/output/result.json` with all original contract fields/types and case_id, plus permitted additional metadata: actual artifact paths, status, sources, uncertainty, missing inputs, checks run, unresolved deviations, version/hash manifest and change log. Use complete only if all mandatory outputs/checks exist. Distinguish `missing_input`, `unverifiable`, and `execution_failure`; use the contract's status vocabulary if it defines one. Retain useful editable output on partial failure. Validate JSON and check every declared path exists. Include neither unsupported benchmark claims nor invented success flags.
6. Run `python $SKILL/scripts/verify_delivery.py --deck /app/output/talk.pptx --plan /app/work/plan.json --evidence /app/output/evidence.json --result /app/output/result.json --pdf /app/output/preview/talk.pdf --out /app/output/delivery-check.json`, adapting paths to the case. This reconciles actual slide count, evidence coverage, case ID, meaningful notes, sources and preview. If pypdf is available it also counts PDF pages. Fix errors and review warnings; retain all actual checks. It cannot certify source interpretation, visual fit or the complete original JSON contract. Copy the final plan and input/template inspection into the deliverable for reruns; record any path relocation.

## Failures and honest boundaries

- Missing template: report it; do not claim inheritance from a default theme. Missing starting deck in an edit task: do not pretend to have migrated it. Produce the most useful permitted partial output with a precise missing-input list.
- Missing source figure: use verified text/table evidence or a clearly marked missing-figure region; never create a scientific-looking substitute. Preserve uncertainty in slide and notes.
- Template uses unsupported objects/fonts: preserve originals, isolate affected slides and inspect rendering. Do not drop diagrams/charts silently.
- Export unavailable: retain PPTX/evidence, log actual commands/errors, mark previews unavailable and status partial. Delivering a valid PPTX does not certify the complete task.
- Reproducibility: preserve input hashes, plan, tool versions, template/layout selection, source mapping and modification log. Re-run from the immutable input, not from an already modified output; avoid cumulative duplication.

Read `references/plan-interface.md` for a complete illustrative invocation. Do not submit its example as an official case answer. Scientific correctness and visual quality require active Agent judgement beyond the helper's structural checks.

## Conservative local editing
For a narrow correction use `python $SKILL/scripts/local_edit.py original.pptx edits.json revised.pptx`. Input edits is an array: [{"slide":1,"old":"Exact run text","new":"Corrected text"}]. Inspect actual XML runs first. The tool requires a unique exact run match and refuses ambiguous edits. It preserves all unrelated package parts byte-for-byte, including masters, charts and notes, and writes revised.diff.json with changed parts and version hashes. Multi-run text requires deliberate native API editing. Update affected scientific evidence, captions and notes separately; then audit and render. Keep prior versions for rollback. A byte diff does not prove visual fit or scientific correctness.
