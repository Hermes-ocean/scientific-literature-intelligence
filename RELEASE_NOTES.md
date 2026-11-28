# Release notes

## 0.1.0 — 2026-11-28 (pre-release)

- First packaged Codex Agent Skill for section-aligned scientific paper reading and evidence traceability.
- Includes the Skill instructions, reader workflows, field/evidence references, JSON Schema, Markdown templates, document inspection and validation scripts, and a fictional end-to-end example.
- Supports PDF, DOCX, TXT, and Markdown intake subject to the dependency and extraction limits in `README.md`.
- Reports page/line anchors, figure captions, uncertainty, parse warnings, and manual review requirements.
- Verified against local Gelli 2025, Kwon 2026, and Hunt 2024 paper materials. Hunt retains a Unicode extraction warning and the evidence reviews still require human semantic review. These are development tests, not the contest's official cases.
- No public GitHub repository has been created. See `GITHUB_URL.txt`.

## Release boundary

This pre-release does not claim general scientific entailment verification, reliable PDF table-cell extraction, automatic OCR, full double-column reading-order correction, or complete automated Figure/Panel recognition. See the release preparation report and README for the tested limits.
