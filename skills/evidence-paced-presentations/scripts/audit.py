#!/usr/bin/env python3
"""Structural audit only: no semantic, rendered-quality, or benchmark certification."""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main"}


def audit(plan_path, deck=None):
    plan_path = Path(plan_path).resolve()
    p = json.loads(plan_path.read_text(encoding="utf-8-sig"))
    errors, warnings = [], []
    def require(condition, message):
        if not condition:
            errors.append(message)
    def local(value):
        path = Path(value)
        return path if path.is_absolute() else plan_path.parent/path
    require(bool(p.get("case_id")), "Missing case_id")
    sources, evidence = {}, {}
    hashes = {}
    for source in p.get("sources", []):
        sid = source.get("id")
        require(bool(sid) and sid not in sources, f"Missing/duplicate source ID: {sid}")
        sources[sid] = source
        path = local(source.get("path", ""))
        require(path.is_file(), f"Source missing: {path}")
        if path.is_file():
            hashes[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    for item in p.get("evidence", []):
        eid = item.get("id")
        require(bool(eid) and eid not in evidence, f"Missing/duplicate evidence ID: {eid}")
        evidence[eid] = item
        require(item.get("source_id") in sources, f"{eid}: unknown source")
        require(bool(item.get("locator")) and bool(item.get("support")), f"{eid}: missing location/support")
        require(item.get("strength") in ("direct", "author_interpretation", "presenter_inference"),
                f"{eid}: invalid strength")
        if item.get("strength") == "presenter_inference":
            require(bool(item.get("caveat")), f"{eid}: inference needs caveat")
    slides = p.get("slides", [])
    require(bool(slides), "No slides")
    mains = [s for s in slides if not s.get("backup", False)]
    require(p.get("expected_main_slides") == len(mains), "Main slide count differs from explicit contract")
    require(p.get("expected_total_slides") == len(slides), "Total slide count differs from explicit contract")
    total = 0
    for i, slide in enumerate(slides, 1):
        secs = slide.get("seconds")
        require(isinstance(secs, (int, float)) and secs >= 0, f"Slide {i}: invalid seconds")
        if slide in mains and isinstance(secs, (int, float)):
            total += secs
        if slide.get("role") not in ("title", "agenda", "divider"):
            require(bool(slide.get("notes", "").strip()), f"Slide {i}: missing notes")
            require(bool(slide.get("claims")), f"Slide {i}: missing atomic claims")
        for claim in slide.get("claims", []):
            require(bool(claim.get("text")), f"Slide {i}: empty claim")
            refs = claim.get("evidence_ids", [])
            require(bool(refs) or bool(claim.get("uncertainty")), f"Slide {i}: unsupported unqualified claim")
            for eid in refs:
                require(eid in evidence, f"Slide {i}: unknown evidence {eid}")
        for image in slide.get("images", []):
            require(local(image["path"]).is_file(), f"Slide {i}: missing image {image['path']}")
    talk = p.get("talk_seconds")
    buffer = p.get("buffer_seconds", 0)
    require(isinstance(talk, (int, float)) and talk > 0, "Missing/invalid talk_seconds")
    require(isinstance(buffer, (int, float)) and buffer >= 0, "Invalid buffer_seconds")
    if isinstance(talk, (int, float)) and isinstance(buffer, (int, float)):
        require(total+buffer <= talk, f"Over time: {total}+{buffer} > {talk} seconds")
        if total < 0.7*talk:
            warnings.append("Talk uses less than 70% of allocation; verify narration estimate")
    if deck:
        path = Path(deck)
        require(path.is_file(), f"Missing deck: {path}")
        if path.is_file():
            try:
                with zipfile.ZipFile(path) as archive:
                    require(archive.testzip() is None, "PPTX ZIP integrity failure")
                    names = archive.namelist()
                    presentation = ET.fromstring(archive.read("ppt/presentation.xml"))
                    require(len(presentation.findall("p:sldIdLst/p:sldId", NS)) == len(slides),
                            "Actual PPTX slide count differs from plan")
                    require(any(n.startswith("ppt/slideMasters/") and n.endswith(".xml") for n in names),
                            "PPTX has no slide master")
                    require(any(n.startswith("ppt/slideLayouts/") and n.endswith(".xml") for n in names),
                            "PPTX has no slide layout")
                    if not any(n.startswith("ppt/notesSlides/notesSlide") and n.endswith(".xml") for n in names):
                        errors.append("PPTX has no notes parts")
            except (zipfile.BadZipFile, KeyError, ET.ParseError) as exc:
                errors.append(f"Invalid PPTX structure: {exc}")
    warnings.append("Not checked automatically: full source accuracy, original output_contract, template fidelity, per-slide rendered appearance, Q&A quality")
    return {"case_id": p.get("case_id"), "structural_pass": not errors,
            "main_slides": len(mains), "total_slides": len(slides), "speaking_seconds": total,
            "source_sha256": hashes, "errors": errors, "warnings": warnings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan")
    parser.add_argument("--deck")
    parser.add_argument("--out")
    args = parser.parse_args()
    report = audit(args.plan, args.deck)
    content = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(content+"\n", encoding="utf-8")
    print(content)
    raise SystemExit(0 if report["structural_pass"] else 1)


if __name__ == "__main__":
    main()
