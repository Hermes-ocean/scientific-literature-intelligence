# Source, layout and delivery decisions

## Evidence extraction

Read PDF text with page delimiters retained, then inspect actual figures/captions on rendered pages. A search hit is a locator, not a complete interpretation. Read adjacent paragraphs for definitions and caveats. If OCR is used, compare numbers, decimal points, minus signs and Greek symbols with the page image. Hash inputs before changes. Record PDF file page and printed page separately. Evidence records should link a specific claim/figure/table cell, not merely list the whole paper.

Extract a claim ledger before slides: question, design/population, measurements, key results with units and uncertainty, interpretation, limitations. Include contradictory findings rather than selecting only attractive figures. When a source deck exists compare its coverage to the original paper and record any correction. Citation text must identify the study accurately; avoid inventing DOI/authors from labels. Qualify exploratory, simulated, animal, in vitro or observational findings.

## Template inventory and routing

Inspect all masters and layouts. Choose the index in `layouts_flat` (not per-master local index). Title placeholder types TITLE and CENTER_TITLE are interchangeable candidates; body candidates can be BODY, OBJECT, or text-capable placeholders. Numeric placeholder IDs are arbitrary. Inherit the real layout before adding new shapes. Do not replace an entire slide with an image of it. A target deck containing example slides can be used as the template: builder removes sample slides by default, retaining its actual masters and layouts. `keep_template_slides` is only for explicitly requested template-content preservation.

For existing presentations, `import_slide` copies actual OPC parts recursively, including charts, workbooks, media and hyperlinks. It redirects the imported slide to the selected target layout, scales native shape geometry to target dimensions and remaps compatible placeholders. It strips source slide-background overrides by default. This is a starting migration, not automatic aesthetic repair: local run-level fonts, source colors, groups, SmartArt/embedded content and complex animation effects can remain. Inspect/reformat through python-pptx/OOXML or available native tooling. Retain chart values and worksheet parts. Do not turn a chart into a screenshot to simplify verification.

## Repair priority

Fix factual error or missing required content first; then invalid file/missing relationships; then clipping/unreadable figures; then inheritance/layout violations; then typography/spacing. Keep exact slide count: redistribute or summarize without losing scientific distinctions. Default readable font sizes are a starting point only; explicit template constraints win. Avoid chart axis font sizes below comfortable viewing at the talk's expected screen size. Use tables only when their cells remain readable; a highlighted subset plus notes can preserve detail more effectively.

Apply fixes as rules to all matching pages and render the whole deck again. Use a compact page review array: slide, expected role, claim/source checked, layout/master, preview path, observed defect, action, unresolved uncertainty. Mark checks not performed as not performed, not passed. A fit estimate or ZIP integrity check cannot establish rendered fidelity.

## Runtime evidence

Retain commands, return codes, stderr, tool versions, actual elapsed time and changed page IDs. Hash final PPTX and exports after repairs. If comparing versions locally, use the same source, template, slide constraints and renderer, and record only actual observations. Platform baseline/skill comparisons and official scores come from the evaluator; no local synthetic run is a substitute.
