#!/usr/bin/env python3
"""Assertions for known regression fixtures; never assesses scientific semantics."""
import argparse, json, sys
from pathlib import Path

def fail(errors, message):
    if not message: errors.append(message)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("--expect-pages", type=int)
    ap.add_argument("--expect-sections", nargs="*")
    ap.add_argument("--expect-figures", nargs="*")
    ap.add_argument("--forbid-section", action="append", default=[])
    args = ap.parse_args()
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    errors=[]; warnings=[]
    if args.expect_pages is not None and manifest.get("pages_detected") != args.expect_pages:
        errors.append(f"pages_detected expected {args.expect_pages}, got {manifest.get('pages_detected')}")
    headings=[x.get("heading", "") for x in manifest.get("sections", [])]
    folded={x.casefold() for x in headings}
    for expected in args.expect_sections or []:
        if expected.casefold() not in folded: errors.append(f"missing expected section: {expected}")
    for forbidden in args.forbid_section:
        if any(forbidden.casefold() in x.casefold() for x in headings): errors.append(f"forbidden section present: {forbidden}")
    figures={x.get("figure_id") for x in manifest.get("figures", [])}
    for expected in args.expect_figures or []:
        if expected not in figures: errors.append(f"missing expected figure: {expected}")
    for figure in manifest.get("figures", []):
        if not figure.get("caption") or figure.get("caption_line_end", 0) < figure.get("caption_line_start", 1):
            errors.append(f"incomplete figure caption record: {figure.get('figure_id')}")
    normal=manifest.get("normalization", {})
    if not isinstance(normal.get("ligatures_normalized", {}), dict): errors.append("missing normalization audit")
    if manifest.get("document_type") == "pdf" and manifest.get("table_detection", {}).get("status") != "not_reliably_supported_for_pdf_layouts":
        errors.append("PDF table capability not explicitly disclosed")
    report={"valid":not errors,"errors":errors,"warnings":warnings,"scope":"Structural regression only; semantic evidence support is not assessed."}
    print(json.dumps(report, ensure_ascii=False, indent=2)); return 0 if not errors else 1
if __name__ == "__main__": sys.exit(main())
