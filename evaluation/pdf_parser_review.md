# PDF parser review and targeted repair — 2026-11-28

## Scope and safety

Reviewed source: the existing local Gelli et al. PDF manifest and normalized text. The PDF was read locally only; it was not copied, moved, altered, committed, or uploaded. This review does not make scientific claims from the paper.

## Before repair (observed fixture)

The existing manifest recorded 17 pages and Figure 1–4 start positions. It incorrectly recorded `method. Transformations were carried out...` as a section because the previous expression matched a section-word prefix rather than a whole heading. Its Figure `label` values were limited by `[:180]`; the normalized source shows that Figure 1–4 captions span multiple lines, so their panel/statistical content was lost from the manifest. `tables: []` was ambiguous: the parser only looked for `Table N` text labels and did not disclose that it cannot reconstruct PDF table layouts. Ligatures such as `ﬁ` and `ﬂ` remained untracked.

## Repair

- `scripts/document_inspector.py`: uses full-line canonical heading matching for named article/STAR Methods headings; skips bullet navigation entries; preserves Markdown headings as trusted structure; emits PDF-page plus normalized-line locators. During the first post-repair run, generic title-case inference produced false positives from running headers, author blocks and references; it was removed for PDFs because extracted text does not retain enough layout evidence. This favors explicit structure over guessed hierarchy.
- `str.maketrans()` returns integer Unicode-code-point keys. The ligature source map is now retained separately as `LIGATURE_REPLACEMENTS`, while `LIGATURES` remains the translation map. Counting iterates source strings from the former; translation uses the latter. This fixes the `TypeError` without broadening character replacement.
- The inspector normalizes only unambiguous Unicode typographic ligatures (`ﬁ`, `ﬂ`, `ﬀ`, `ﬃ`, `ﬄ`, `ﬅ`, `ﬆ`), reports counts under `normalization`, and leaves unrecognized suspicious code points intact with warnings.
- Figure records now retain full `caption`, caption start/end lines, detected panel IDs and a separate truncated `display_label`. The legacy `label` contains the full caption for compatibility.
- PDF manifests now include an explicit `table_detection` capability statement.
- `anchor_validator.py` now validates an optional `normalized_line_start` against the normalized source and page marker. It still explicitly does not validate semantic support.
- `scripts/regression_check.py` checks structural fixture expectations only.

## Post-repair execution

Executed locally with the installed CPython 3.15.2 runtime after the ligature-map repair. The original PDF remained read-only.

```powershell
$pdf = '<absolute path to the local Gelli 2025 PDF>'
py scripts\document_inspector.py $pdf --output-dir out\pdf-regression
py scripts\regression_check.py 'out\pdf-regression\Gelli 等 - 2025 - Enhancing intestinal absorption of a macromolecule through engineered probiotic yeast in the murine.manifest.json' --expect-pages 17 --expect-sections Introduction Results Discussion 'METHOD DETAILS' --expect-figures 'Figure 1' 'Figure 2' 'Figure 3' 'Figure 4' --forbid-section 'method. Transformations'
py scripts\anchor_validator.py examples\sample_output.json --manifest out\minimal_input.manifest.json
py scripts\note_validator.py examples\sample_output.json --markdown examples\sample_notes.md --skill-root .
```

## Verification matrix

| Check | Pre-repair | Post-repair status |
|---|---|---|
| Python syntax check | not applicable | passed (`py_compile`) |
| PDF text / 17 pages | observed pass | passed |
| Introduction, Results, Discussion, METHOD DETAILS | three first headings plus METHOD DETAILS observed | passed |
| Body sentence not section | failed | passed: forbidden `method. Transformations` absent |
| Figure 1–4 full captions / panels | failed (180-char truncation) | passed: caption lengths 1043, 1066, 822, 797; panels A–D, A–E, A–C, A–F |
| Ligature audit | absent | passed: `ﬁ` 95 and `ﬂ` 33 normalized |
| Unknown-character warning | absent | not tested: this fixture produced no unresolved code points |
| PDF table capability disclosure | absent | passed: `not_reliably_supported_for_pdf_layouts` |
| Manifest/anchor locators | page only / partial | manifest page/normalized-line locators emitted; real-PDF evidence ledger not supplied, so anchor validation and semantic support remain untested |
| Markdown regression | passed before repair | passed |

No semantic entailment, visual PDF table extraction, scanned-PDF OCR, or printed-page-number verification is claimed by this repair.
