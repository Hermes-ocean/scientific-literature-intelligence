# Portable toolkit interface (v1)

Set `SKILL` to the directory containing SKILL.md. Python 3.10+, python-pptx 1.0.2+; external render tools optional but actual previews required for complete delivery. Install missing Python dependencies with `python -m pip install -r "$SKILL/requirements.txt"` only when needed and permitted. Scripts never download papers, fonts or templates.

```
python "$SKILL/scripts/decktool.py" inspect /input/template.pptx --out /app/work/template.json
python "$SKILL/scripts/check_plan.py" /app/work/plan.json --out /app/work/plan-check.json
python "$SKILL/scripts/decktool.py" build /app/work/plan.json --out /app/output/talk.pptx
python "$SKILL/scripts/decktool.py" audit /app/output/talk.pptx --plan /app/work/plan.json --out /app/output/structural-audit.json
python "$SKILL/scripts/decktool.py" render /app/output/talk.pptx --dir /app/output/preview
```

Paths inside plan.json are resolved relative to that plan file. Absolute case paths are accepted. All coordinates are inches. `layout` is a zero-based index into inspect's `layouts_flat`, which spans every master. `placeholder` is the template's actual placeholder `idx`, not its order. Omit `box` when writing into a placeholder to inherit its geometry. Native editable text, table and data-backed chart elements can use measured fallback boxes. Theme style is retained unless `font_size`/`font_name` is explicitly specified.

Illustrative synthetic plan, **not an official case answer**:

```json
{
  "case_id": "illustrative-only",
  "template": "/input/template.pptx",
  "expected_slides": 1,
  "slides": [{
    "layout": 0,
    "title": "A measured result and its scope",
    "elements": [{"type": "text", "box": [0.8, 2.1, 10.5, 2.4],
      "text": "Replace with verified scientific content", "font_size": 24}],
    "citation": "Illustrative interface only",
    "sources": [],
    "source_exception": "Synthetic demonstration, no scientific assertion",
    "notes": "Explain the claim, evidence, caveat and transition here."
  }]
}
```

Slide keys: `layout` (required); `title`; `title_box` (optional fallback rectangle); `elements`; `citation`; `citation_box`; `notes`; `sources` array; optional `source_exception` for nonfactual navigation pages. If title placeholder is absent the fallback is recorded. Every scientific page needs actual sources.

Element keys:

- text: `text` (string; newlines become separate paragraphs), optional `placeholder`, `box`, `font_size`, `font_name`. Formatting inherits placeholder paragraph/run properties where possible.
- image: `path`, `box` or picture-placeholder ID, optional `caption`. Image is contained without distortion, including inside picture placeholders. It remains an image; do not describe it as an editable chart. Use real scientific source images and complete captions/locators.
- table: `rows` (rectangular strings/numbers), `box`, optional font settings. Native editable table. Check numerical values and units against source; renderer review still required.
- chart: `categories`, `series` array of `{name,values}`, `box`, optional `chart_type` (`column`, `bar`, `line`). Native chart with embedded editable workbook. All values must come from actual source data. Supported basic charts do not support faithful survival/scatter/error-bar reconstruction; use native editing or preserve source instead of forcing an inappropriate type.

Migration slide keys: `import_slide: {"path":"/input/starting.pptx","slide":3}` (1-based) plus selected `layout`; original editable objects and dependencies are copied. Optional `title`, `notes`, `citation` and `elements` modify/add to the imported page. Original notes are retained if notes is omitted. Compatible placeholders are remapped by type/target IDs; unmatched placeholders become ordinary native objects and are logged. Inspect and repair remaining direct formatting. For a scientific object requiring unsupported modification, retain it and document the limitation.

Each slide's `sources` entries are free-form detailed records, preferably:
```
{"claim":"short exact claim", "file":"/input/paper.pdf", "pdf_page":5,
 "printed_page":"104", "section":"Results", "figure":"Fig. 2b",
 "excerpt":"short verified excerpt", "uncertainty":"population/measurement limitation"}
```

Generated companions next to talk.pptx: `evidence.json` (case/page/claim/source map), `build-log.json` (input hashes, edits, warnings, library version). They do not replace the organizer's result.json contract. Audit exits 2 for structural errors, 0 otherwise; warnings still need review. Render exits nonzero on unavailable/failed PDF conversion and records whether PNGs were generated. Missing files or invalid plans fail with a readable JSON error on stderr; previous outputs are not silently deleted.

Optional `duration_seconds` on the plan and `seconds` on individual slides make talk pacing checkable. The coverage checker verifies referenced local files, source locators, count, notes and planned timing; it cannot determine whether an excerpt actually supports a claim. Do not use `source_exception` to exempt scientific assertions. Navigation-only exceptions and synthetic demonstrations must explain why no scientific source applies.

Version 1.2 chart options: `category_axis_title`, `value_axis_title` (include units), `label_font_size` (default 14), `number_format` (Excel style), `minimum_scale`, `maximum_scale`. A legend is enabled for multiple series. Set scales from the scientific comparison; never adjust scales to exaggerate differences. Error bars, scatter and survival plots require other native tooling or faithful source figures.

After final editing and real export, run:
```
python "$SKILL/scripts/verify_delivery.py" --deck /app/output/talk.pptx --plan /app/work/plan.json --evidence /app/output/evidence.json --result /app/output/result.json --pdf /app/output/preview/talk.pdf --out /app/output/delivery-check.json
```
This verifies real artifacts and produces hashes. Exit 2 means a mechanical error; warnings require review. The optional pypdf package enables real PDF page counting; otherwise use pdfinfo/the organizer renderer. A missing PDF is a reported error, not synthesized output. Original task-specific output fields remain the Agent's responsibility.
