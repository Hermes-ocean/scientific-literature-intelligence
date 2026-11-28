# Real-paper end-to-end test — 2026-11-28

## Input and scope

- Input identifier: `gelli-2025-real-pdf`
- Read-only input: the local Gelli 2025 PDF identified by `gelli-2025-real-pdf` (private absolute path omitted)
- Output directory: `out/end-to-end-gelli-2026-11-28`
- Generated deliverables: `paper_notes.md`, `evidence_ledger.json`, this report.

## Actual commands

```powershell
$python = 'python'
$pdf = '<absolute path to the local Gelli 2025 PDF>'
& $python scripts\document_inspector.py $pdf --output-dir out\pdf-regression
& $python scripts\note_validator.py out\end-to-end-gelli-2026-11-28\evidence_ledger.json --markdown out\end-to-end-gelli-2026-11-28\paper_notes.md --skill-root .
& $python scripts\anchor_validator.py out\end-to-end-gelli-2026-11-28\evidence_ledger.json --manifest 'out\pdf-regression\Gelli 等 - 2025 - Enhancing intestinal absorption of a macromolecule through engineered probiotic yeast in the murine.manifest.json'
```

## Actual results

| Check | Observed result |
|---|---|
| `document_inspector.py` on the real PDF | passed; `text_available: true`, `pages_detected: 17`, no parser warnings |
| Main sections | present: Introduction, Results, Discussion, METHOD DETAILS |
| Figure 2 availability | passed; Figure 2 caption spans normalized lines 218–224 on PDF p.5 and records panels A–E |
| `note_validator.py` | passed: `valid: true`, no errors/warnings |
| `anchor_validator.py` | passed after one corrected page/line anchor: `valid: true`, no errors/warnings |
| `regression_check.py` | passed: `valid: true`, 17 pages/required sections/Figure 1–4; prohibited body sentence absent |
| Markdown/ledger consistency | manually checked: 20 note evidence IDs, 20 ledger records, zero note IDs missing from ledger; Figure 2 panels A–E all present |

The first anchor-validator run reported `e18: page_number disagrees with normalized line`. Inspection showed normalized line 333 follows the PDF p.9 marker, not p.8; the ledger was corrected to PDF page 9 and the validator was rerun successfully. This is a location correction, not a change in the claim's semantic classification.

## Observed source capabilities used

- Manifest: 17 PDF pages; primary headings include Introduction, Results, Discussion and METHOD DETAILS.
- Figure 2 manifest entry: caption lines 218–224 on PDF p.5; panels A–E retained.
- Evidence records use page number, source heading, normalized start/end line, and Figure/Panel where applicable.

## Limitations and next improvements

1. Validators currently validate structure and anchor existence/page-line consistency; they do not evaluate semantic entailment.
2. Figure 2 captions were inspected from extracted text; plotted values and image-only annotations were not visually reviewed.
3. PDF table cells and supplementary material are not reliably extracted. Next improvements: visual Figure/Table review, a semantic claim-to-source audit stage, and robust PDF subsection detection without false-positive headers.
