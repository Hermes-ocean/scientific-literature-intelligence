---
name: scientific-literature-intelligence
description: Read scientific papers into evidence-traceable, section-aligned structured notes. Use for paper intake, section or figure deep reading, claim verification, knowledge extraction, and comparison; do not use to invent findings when source material is absent.
metadata:
  short-description: Evidence-traceable paper reading
---

# Scientific Literature Intelligence

Create teaching-oriented notes grounded in the supplied paper, preserving its real structure rather than imposing a standard article template. The deliverable is a JSON result conforming to `templates/result.schema.json`, plus a Markdown note derived from `templates/`.

## Intake and routing

Accept a local PDF, DOCX, TXT, Markdown file, extracted text with page markers, or a list of prior JSON results for comparison. First run `scripts/document_inspector.py` to build a deterministic manifest. If parsing cannot proceed, return a valid JSON result with a specific status/warning; never infer unseen content.

- Whole-paper requests: read `workflows/paper_intake.md`, then `workflows/section_reading.md`.
- Methods, Results, Figures, Discussion: load only the matching workflow.
- Claim checking: read `workflows/evidence_audit.md` and distinguish support from co-occurrence.
- Knowledge cards/comparison: read the matching workflow.

## Non-negotiable evidence practice

Read `references/evidence_anchor_spec.md` before producing claims. Every substantive result, numerical value, experimental condition, or conclusion gets a `claim_id` and supporting `evidence_id`, or is explicitly marked `no_direct_evidence`. Use page, original section, and a short locator phrase whenever available. `verified` means the supplied source was actually inspected; it never means scientific truth. Keep excerpts short and locational.

## Output discipline

Use exact source headings and order. Do not create Results/Discussion sections that are absent. Mark paper-card fields with one of `reported`, `not_reported`, `unable_to_determine`, `not_applicable`, or `conflicting`. Separate direct observation, warranted inference, author interpretation, and independent learning/transfer advice. For missing material use the precise error categories in `references/quality_control.md`.

## Helpers

`document_inspector.py` produces a manifest and normalized page-aware text for TXT/MD, DOCX (optional `python-docx`), and text PDFs (optional `pypdf`). `anchor_validator.py` validates JSON anchors against that manifest. `note_validator.py` validates schema, required Markdown sections, resource links, and claim/evidence relations. Install optional dependencies only as documented in `scripts/requirements.txt`.

## Completion

For visual figures, run `scripts/render_pdf.py` with `--page N` or `--manifest ... --figure "Figure N"`; use `--panel A --clip x0 y0 x1 y1` for a reviewer-selected normalized page crop. Render success does not mean visual verification. Inspect images and record the scope separately; never estimate exact numerical values from graph appearance.

Use `scripts/evidence_audit.py RESULT --manifest MANIFEST --markdown NOTES` for full Schema validation, exact excerpt/span checks, ID and Figure/Panel checks, and selected semantic-risk rules. Review `manual_review_required` even when `valid` is true. Run `scripts/third_round_test.py` only for the local Gelli development fixture; it requires that locally authorized PDF and is not a general Skill dependency.

Run `note_validator.py` and, when a manifest exists, `anchor_validator.py`. Report validation warnings as warnings, not silent fixes. See `README.md` for commands and the explicitly fictional example.
