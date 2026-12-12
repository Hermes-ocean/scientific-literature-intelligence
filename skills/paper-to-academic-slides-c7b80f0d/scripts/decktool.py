#!/usr/bin/env python3
"""Inspect, build, structurally audit and genuinely render editable template decks."""
import argparse
import copy
import hashlib
import json
import math
import os
import posixpath as pp
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import pptx
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
      "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
      "ct": "http://schemas.openxmlformats.org/package/2006/content-types"}
RID = "{" + NS["r"] + "}id"
EMU = 914400


def write(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def layouts(prs):
    return [lo for master in prs.slide_masters for lo in master.slide_layouts]


def box(shape):
    return [round(v / EMU, 4) for v in (shape.left, shape.top, shape.width, shape.height)]


def shape_info(s):
    out = {"id": s.shape_id, "name": s.name, "type": str(s.shape_type), "box": box(s)}
    if s.is_placeholder:
        out["placeholder"] = {"idx": s.placeholder_format.idx, "type": str(s.placeholder_format.type)}
    if s.has_text_frame:
        out["text"] = s.text
        out["runs"] = [{"text": r.text, "font": r.font.name,
                        "size_pt": r.font.size.pt if r.font.size else None}
                       for p in s.text_frame.paragraphs for r in p.runs]
    if s.has_table:
        out["table"] = [[c.text for c in row.cells] for row in s.table.rows]
    if s.has_chart:
        out["chart"] = {"type": str(s.chart.chart_type), "series": [s.name for s in s.chart.series]}
    if hasattr(s, "shapes"):
        out["children"] = [shape_info(x) for x in s.shapes]
    return out


def inspect(path):
    prs = Presentation(str(path))
    return {"file": str(Path(path).resolve()), "sha256": sha(path),
            "python_pptx": pptx.__version__, "size_inches": [prs.slide_width / EMU, prs.slide_height / EMU],
            "masters": [{"part": str(m.part.partname), "name": m.name} for m in prs.slide_masters],
            "layouts_flat": [{"index": i, "name": lo.name, "part": str(lo.part.partname),
                              "master": str(lo.slide_master.part.partname),
                              "shapes": [shape_info(s) for s in lo.shapes]} for i, lo in enumerate(layouts(prs))],
            "slides": [{"slide": i, "layout": s.slide_layout.name,
                        "layout_part": str(s.slide_layout.part.partname),
                        "master_part": str(s.slide_layout.slide_master.part.partname),
                        "notes": s.notes_slide.notes_text_frame.text if s.has_notes_slide and s.notes_slide.notes_text_frame else "",
                        "shapes": [shape_info(x) for x in s.shapes]}
                       for i, s in enumerate(prs.slides, 1)]}


def relpath(part):
    return pp.join(pp.dirname(part), "_rels", pp.basename(part) + ".rels")


def resolve(part, target):
    return pp.normpath(pp.join(pp.dirname(part), target)) if not target.startswith("/") else target.lstrip("/")


def xmlbytes(root):
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def import_native(dest, source, slide_number, layout_part, marker):
    """OPC graph copy; preserve charts/workbooks/media instead of rasterizing."""
    with zipfile.ZipFile(dest) as z:
        dst = {n: z.read(n) for n in z.namelist()}
    with zipfile.ZipFile(source) as z:
        src = {n: z.read(n) for n in z.namelist()}
    pres = ET.fromstring(src["ppt/presentation.xml"])
    ids = pres.find("p:sldIdLst", NS)
    if ids is None or not 1 <= slide_number <= len(ids):
        raise ValueError("import_slide.slide is outside the source deck")
    presrels = ET.fromstring(src["ppt/_rels/presentation.xml.rels"])
    rid = ids[slide_number - 1].get(RID)
    source_part = next(resolve("ppt/presentation.xml", r.get("Target")) for r in presrels if r.get("Id") == rid)
    ctypes = ET.fromstring(dst["[Content_Types].xml"])
    srcct = ET.fromstring(src["[Content_Types].xml"])
    overrides = {x.get("PartName").lstrip("/"): x.get("ContentType") for x in srcct if x.tag.endswith("Override")}
    defaults = {x.get("Extension"): x.get("ContentType") for x in srcct if x.tag.endswith("Default")}
    knownext = {x.get("Extension") for x in ctypes if x.tag.endswith("Default")}
    mapping = {}

    def clone(part):
        if part in mapping:
            return mapping[part]
        if part not in src:
            raise ValueError("Missing source OPC part: " + part)
        # python-pptx renumbers slide parts on save. Keep the appended slide at
        # its final canonical location so cached relative relationship targets
        # remain valid when it saves the package.
        new = ("ppt/slides/slide" + str(marker) + ".xml") if part == source_part else pp.join("ppt", "asp_import_" + str(marker), part)
        mapping[part] = new
        dst[new] = src[part]
        ext = pp.splitext(part)[1].lstrip(".")
        if part in overrides:
            ET.SubElement(ctypes, "{" + NS["ct"] + "}Override", PartName="/" + new, ContentType=overrides[part])
        elif ext not in knownext and ext in defaults:
            ET.SubElement(ctypes, "{" + NS["ct"] + "}Default", Extension=ext, ContentType=defaults[ext])
            knownext.add(ext)
        rp = relpath(part)
        if rp in src:
            rr = ET.fromstring(src[rp])
            for r in list(rr):
                if r.get("TargetMode") == "External":
                    continue
                # The imported page uses the real chosen target layout.
                if part == source_part and r.get("Type", "").endswith("/slideLayout"):
                    target = layout_part.lstrip("/")
                else:
                    target = clone(resolve(part, r.get("Target")))
                r.set("Target", pp.relpath(target, pp.dirname(new)))
            dst[relpath(new)] = xmlbytes(rr)
        return new

    newslide = clone(source_part)
    dp = ET.fromstring(dst["ppt/presentation.xml"])
    dr = ET.fromstring(dst["ppt/_rels/presentation.xml.rels"])
    newrid = "rIdAsp" + str(marker)
    ET.SubElement(dr, "{" + NS["rel"] + "}Relationship", Id=newrid,
                  Type=NS["r"] + "/slide", Target=pp.relpath(newslide, "ppt"))
    sl = dp.find("p:sldIdLst", NS)
    if sl is None:
        sl = ET.SubElement(dp, "{" + NS["p"] + "}sldIdLst")
    newid = max([255] + [int(x.get("id")) for x in sl]) + 1
    ET.SubElement(sl, "{" + NS["p"] + "}sldId", {"id": str(newid), RID: newrid})
    dst["ppt/presentation.xml"] = xmlbytes(dp)
    dst["ppt/_rels/presentation.xml.rels"] = xmlbytes(dr)
    dst["[Content_Types].xml"] = xmlbytes(ctypes)
    tmp = Path(dest).with_suffix(".import.tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for n, data in dst.items():
            z.writestr(n, data)
    os.replace(tmp, dest)


def text_set(shape, text, settings=None):
    """Retain the first template paragraph/run properties rather than text_frame.text."""
    settings = settings or {}
    tf = shape.text_frame
    first = tf.paragraphs[0]
    ppr = copy.deepcopy(first._p.pPr) if first._p.pPr is not None else None
    rpr = copy.deepcopy(first.runs[0]._r.rPr) if first.runs and first.runs[0]._r.rPr is not None else None
    tf.clear()
    for i, line in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if ppr is not None:
            old = p._p.pPr
            if old is not None:
                p._p.remove(old)
            p._p.insert(0, copy.deepcopy(ppr))
        r = p.add_run()
        if rpr is not None:
            r._r.insert(0, copy.deepcopy(rpr))
        r.text = line
        if settings.get("font_size"):
            r.font.size = Pt(float(settings["font_size"]))
        if settings.get("font_name"):
            r.font.name = settings["font_name"]
    tf.word_wrap = True


def getbox(el):
    vals = el.get("box")
    if vals is None or len(vals) != 4 or any(not math.isfinite(float(v)) for v in vals):
        raise ValueError("Element requires finite box=[x,y,w,h] or a valid placeholder")
    if float(vals[2]) <= 0 or float(vals[3]) <= 0:
        raise ValueError("box width/height must be positive")
    return [Inches(float(v)) for v in vals]


def build(planpath, output):
    planpath, output = Path(planpath), Path(output)
    plan = json.loads(planpath.read_text(encoding="utf-8-sig"))
    base = planpath.resolve().parent
    def path(v):
        p = Path(v)
        return p if p.is_absolute() else base / p
    template = path(plan["template"])
    prs = Presentation(str(template))
    output.parent.mkdir(parents=True, exist_ok=True)
    changes, warnings = [], []
    hashes = {str(template): sha(template), str(planpath): sha(planpath)}
    if not plan.get("keep_template_slides", False):
        for node in list(prs.slides._sldIdLst):
            prs.part.drop_rel(node.rId)
            prs.slides._sldIdLst.remove(node)
    retained = len(prs.slides)
    prs.save(str(output))
    evidence = []
    for n, spec in enumerate(plan["slides"], retained + 1):
        prs = Presentation(str(output))
        los = layouts(prs)
        idx = spec["layout"]
        if not isinstance(idx, int) or not 0 <= idx < len(los):
            raise ValueError("Invalid flattened layout index for slide " + str(n))
        layout = los[idx]
        if "import_slide" in spec:
            imp = spec["import_slide"]
            source = path(imp["path"])
            hashes[str(source)] = sha(source)
            src = Presentation(str(source))
            original = {s.shape_id: (s.left,s.top,s.width,s.height)
                        for s in src.slides[int(imp["slide"])-1].shapes}
            sx, sy = prs.slide_width / src.slide_width, prs.slide_height / src.slide_height
            import_native(output, source, int(imp["slide"]), str(layout.part.partname), n)
            prs = Presentation(str(output))
            slide = prs.slides[-1]
            available = list(slide.slide_layout.placeholders)
            used = set()
            for sh in slide.shapes:
                x,y,w,h = original[sh.shape_id]
                sh.left, sh.top = round(x * sx), round(y * sy)
                sh.width, sh.height = round(w * sx), round(h * sy)
                if sh.shape_type == 13 and sx != sy:
                    factor = min(sx,sy)
                    sh.width, sh.height = round(w*factor),round(h*factor)
                    sh.left, sh.top = round(x*sx+w*(sx-factor)/2),round(y*sy+h*(sy-factor)/2)
                if sh.is_placeholder:
                    typ = sh.placeholder_format.type
                    match = next((p for p in available if p.placeholder_format.type == typ and p.placeholder_format.idx not in used), None)
                    ph = sh._element.find(".//" + "{" + NS["p"] + "}ph")
                    if match is not None:
                        used.add(match.placeholder_format.idx)
                        ph.set("idx", str(match.placeholder_format.idx))
                        sh.left, sh.top, sh.width, sh.height = match.left, match.top, match.width, match.height
                    elif ph is not None:
                        ph.getparent().remove(ph)
                        warnings.append({"slide": n, "kind": "unmatched_import_placeholder", "shape": sh.name})
            bg = slide._element.cSld.find("{" + NS["p"] + "}bg")
            if bg is not None:
                slide._element.cSld.remove(bg)
            changes.append({"slide": n, "source_slide": imp, "action": "native OPC import; remap geometry/placeholders; inspect direct formatting"})
        else:
            slide = prs.slides.add_slide(layout)
        if "title" in spec:
            title = slide.shapes.title
            if title is None:
                rect = getbox({"box": spec.get("title_box", [0.6, 0.3, prs.slide_width / EMU - 1.2, 0.8])})
                title = slide.shapes.add_textbox(*rect)
                warnings.append({"slide": n, "kind": "title_placeholder_fallback"})
            text_set(title, spec["title"])
        for el in spec.get("elements", []):
            ph = None
            if "placeholder" in el:
                ph = next((x for x in slide.placeholders if x.placeholder_format.idx == el["placeholder"]), None)
                if ph is None:
                    warnings.append({"slide": n, "kind": "missing_placeholder", "idx": el["placeholder"]})
            rect = getbox(el) if "box" in el or ph is None else [ph.left, ph.top, ph.width, ph.height]
            kind = el["type"]
            if kind == "text":
                sh = ph if ph is not None and ph.has_text_frame else slide.shapes.add_textbox(*rect)
                if "box" in el:
                    sh.left, sh.top, sh.width, sh.height = rect
                text_set(sh, el["text"], el)
            elif kind == "image":
                img = path(el["path"])
                hashes[str(img)] = sha(img)
                sh = slide.shapes.add_picture(str(img), rect[0], rect[1])
                scale = min(rect[2] / sh.width, rect[3] / sh.height)
                sh.width, sh.height = round(sh.width * scale), round(sh.height * scale)
                sh.left, sh.top = rect[0] + (rect[2] - sh.width) // 2, rect[1] + (rect[3] - sh.height) // 2
                if ph is not None:
                    ph._element.getparent().remove(ph._element)
                if el.get("caption"):
                    cap = slide.shapes.add_textbox(rect[0], rect[1] + rect[3], rect[2], Inches(0.28))
                    text_set(cap, el["caption"], {"font_size": 11})
            elif kind == "table":
                rows = el["rows"]
                if not rows or not rows[0] or any(len(r) != len(rows[0]) for r in rows):
                    raise ValueError("Table rows must be nonempty and rectangular")
                table = slide.shapes.add_table(len(rows), len(rows[0]), *rect).table
                for ri, row in enumerate(rows):
                    for ci, val in enumerate(row):
                        text_set(table.cell(ri, ci), str(val), el)
                if ph is not None:
                    ph._element.getparent().remove(ph._element)
            elif kind == "chart":
                data = CategoryChartData()
                data.categories = el["categories"]
                for series in el["series"]:
                    if len(series["values"]) != len(el["categories"]):
                        raise ValueError("Chart category/series length mismatch")
                    data.add_series(series["name"], series["values"])
                types = {"column": XL_CHART_TYPE.COLUMN_CLUSTERED, "bar": XL_CHART_TYPE.BAR_CLUSTERED, "line": XL_CHART_TYPE.LINE}
                chart = slide.shapes.add_chart(types[el.get("chart_type", "column")], *rect, data).chart
                chart.has_legend = len(el['series']) > 1
                if chart.has_legend:
                    chart.legend.include_in_layout = False
                    chart.legend.font.size = Pt(el.get('label_font_size', 14))
                for axis, key in ((chart.category_axis, 'category_axis_title'),
                                  (chart.value_axis, 'value_axis_title')):
                    axis.tick_labels.font.size = Pt(el.get('label_font_size', 14))
                    if el.get(key):
                        axis.has_title = True
                        text_set(axis.axis_title, el[key], {'font_size': el.get('label_font_size', 14)})
                if el.get('number_format'):
                    chart.value_axis.tick_labels.number_format = el['number_format']
                for key in ('minimum_scale', 'maximum_scale'):
                    if key in el:
                        setattr(chart.value_axis, key, float(el[key]))
                if ph is not None:
                    ph._element.getparent().remove(ph._element)
            else:
                raise ValueError("Unsupported element type: " + str(kind))
        if spec.get("citation"):
            rect = getbox({"box": spec.get("citation_box", [0.6, prs.slide_height / EMU - 0.55, prs.slide_width / EMU - 1.2, 0.3])})
            text_set(slide.shapes.add_textbox(*rect), spec["citation"], {"font_size": 11})
        if "notes" in spec or "import_slide" not in spec:
            notes = slide.notes_slide.notes_text_frame
            if notes is not None:
                refs = [' · '.join(str(s[k]) if k!='pdf_page' else 'PDF p. '+str(s[k])
                                   for k in ('file','pdf_page','section','figure','table','data_locator','uncertainty')
                                   if s.get(k)) for s in spec.get('sources',[])]
                notes.text = spec.get("notes", "") + ("\n\nSOURCE LOCATORS\n" + "\n".join(refs) if refs else "")
        evidence.append({"slide": n, "claim": spec.get("claim") or spec.get("title") or (slide.shapes.title.text if slide.shapes.title is not None else None), "layout": idx,
                         "role": spec.get("role"), "seconds": spec.get("seconds"), "citation": spec.get("citation"),
                         "uncertainty": spec.get("uncertainty"), "changes": spec.get("changes", []),
                         "source_slide": spec.get("import_slide"), "sources": spec.get("sources", []),
                         "source_exception": spec.get("source_exception")})
        prs.save(str(output))  # Keep a usable partial deck if later pages fail.
        write(output.parent / "evidence.json", {"case_id": plan.get("case_id"), "pages": evidence,
                                               "build_status": "partial"})
    if plan.get("expected_slides") is not None and len(prs.slides) != plan["expected_slides"]:
        raise ValueError("Final count does not match expected_slides; partial deck retained")
    write(output.parent / "evidence.json", {"case_id": plan.get("case_id"), "pages": evidence,
                                           "build_status": "built_not_reviewed"})
    write(output.parent / "build-log.json", {"input_sha256": hashes, "output_sha256": sha(output),
                                            "python_pptx": pptx.__version__, "changes": changes,
                                            "warnings": warnings, "scientific_validation": "not performed by script"})
    return {"pptx": str(output), "slides": len(prs.slides), "warnings": warnings}


def audit(deck, planpath=None):
    prs = Presentation(str(deck))
    issues = []
    def issue(level, kind, **kw):
        issues.append(dict(level=level, kind=kind, **kw))
    with zipfile.ZipFile(deck) as z:
        names = set(z.namelist())
        bad = z.testzip()
        if bad:
            issue("error", "zip_crc", part=bad)
        for rp in names:
            if not rp.endswith(".rels"):
                continue
            owner = "" if rp == "_rels/.rels" else pp.join(pp.dirname(pp.dirname(rp)), pp.basename(rp)[:-5])
            for r in ET.fromstring(z.read(rp)):
                if r.get("TargetMode") == "External":
                    continue
                target = resolve(owner, r.get("Target"))
                if target not in names:
                    issue("error", "broken_relationship", part=rp, target=target)
    for i, slide in enumerate(prs.slides, 1):
        if not slide.has_notes_slide or not slide.notes_slide.notes_text_frame or not slide.notes_slide.notes_text_frame.text.split('SOURCE LOCATORS')[0].strip():
            issue("warning", "missing_notes", slide=i)
        for s in slide.shapes:
            if min(s.left, s.top) < -Inches(0.02) or s.left + s.width > prs.slide_width + Inches(0.02) or s.top + s.height > prs.slide_height + Inches(0.02):
                issue("warning", "out_of_bounds", slide=i, shape=s.name, box=box(s))
            if s.has_text_frame and s.text.strip():
                tf = s.text_frame
                height = 0
                width = max(1, s.width - tf.margin_left - tf.margin_right) / EMU * 72
                for p in tf.paragraphs:
                    size = max([r.font.size.pt for r in p.runs if r.font.size] or [p.font.size.pt if p.font.size else 24])
                    # Conservative warning only; inherited font metrics require actual rendering.
                    ems = sum(1 if ord(c) > 255 else 0.52 for c in p.text)
                    height += max(1, math.ceil(ems * size / width)) * size * 1.18
                    if size < 10:
                        issue("warning", "small_explicit_font", slide=i, shape=s.name, size=size)
                available = (s.height - tf.margin_top - tf.margin_bottom) / EMU * 72
                if height > available * 1.12:
                    issue("warning", "estimated_text_overflow", slide=i, shape=s.name,
                          estimated_height_pt=round(height), available_height_pt=round(available))
    if planpath:
        p = Path(planpath)
        plan = json.loads(p.read_text(encoding="utf-8-sig"))
        if plan.get("expected_slides") is not None and len(prs.slides) != plan["expected_slides"]:
            issue("error", "slide_count", actual=len(prs.slides), expected=plan["expected_slides"])
        template = Path(plan["template"])
        if not template.is_absolute():
            template = p.resolve().parent / template
        t = Presentation(str(template))
        offset = len(t.slides) if plan.get("keep_template_slides") else 0
        for i, spec in enumerate(plan["slides"], offset):
            if i >= len(prs.slides):
                issue("error", "missing_slide", slide=i + 1)
                continue
            actual = prs.slides[i].slide_layout
            expected = layouts(t)[spec["layout"]]
            # Canonical master XML verifies actual inheritance beyond a layout name.
            if (actual.name != expected.name or actual._element.xml != expected._element.xml
                    or actual.slide_master._element.xml != expected.slide_master._element.xml):
                issue("error", "template_inheritance_mismatch", slide=i + 1)
            if not spec.get("sources") and not spec.get("source_exception"):
                issue("warning", "missing_scientific_source_map", slide=i + 1)
    return {"file": str(deck), "sha256": sha(deck), "slide_count": len(prs.slides),
            "structural_pass": not any(x["level"] == "error" for x in issues),
            "issues": issues, "visual_review": "not performed by script",
            "scientific_review": "not performed by script"}


def render(deck, outdir):
    deck, outdir = Path(deck).resolve(), Path(outdir).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    logs = {"input": str(deck), "sha256": sha(deck), "commands": [], "pdf": None, "pngs": [], "status": "partial"}
    def run(cmd, timeout=150):
        start = time.monotonic()
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=timeout)
            rec = {"argv": cmd, "returncode": p.returncode, "stdout": p.stdout, "stderr": p.stderr}
        except (OSError, subprocess.TimeoutExpired) as e:
            rec = {"argv": cmd, "returncode": -1, "error": str(e)}
        rec["seconds"] = round(time.monotonic() - start, 2)
        logs["commands"].append(rec)
        return rec["returncode"] == 0
    try:
        office = shutil.which("soffice") or shutil.which("libreoffice")
        if not office:
            logs["error"] = "No LibreOffice executable found; use the organizer office-renderer and retain its real log"
            return logs
        with tempfile.TemporaryDirectory(prefix="asp_render_") as tmp:
            profile = (Path(tmp) / "profile").as_uri()
            ok = run([office, "-env:UserInstallation=" + profile, "--headless", "--convert-to", "pdf", "--outdir", tmp, str(deck)])
            pdf = Path(tmp) / (deck.stem + ".pdf")
            if not ok or not pdf.exists() or pdf.stat().st_size < 10 or not pdf.read_bytes().startswith(b"%PDF"):
                logs["error"] = "Office conversion failed or PDF missing/invalid"
                return logs
            finalpdf = outdir / pdf.name
            shutil.copy2(pdf, finalpdf)
            logs["pdf"] = str(finalpdf)
        ppm = shutil.which("pdftoppm")
        if ppm:
            # Unique staging prevents stale PNGs being mistaken for current previews.
            with tempfile.TemporaryDirectory(prefix="asp_png_") as tmp:
                ok = run([ppm, "-png", "-r", "110", str(finalpdf), str(Path(tmp) / "slide")])
                if ok:
                    for img in sorted(Path(tmp).glob("slide-*.png")):
                        dest = outdir / img.name
                        shutil.copy2(img, dest)
                        logs["pngs"].append(str(dest))
        logs["status"] = "pdf_and_png" if logs["pngs"] else "pdf_only"
        logs["visual_review"] = "required; not performed by converter"
        return logs
    finally:
        write(outdir / "render-log.json", logs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    for name in ("inspect", "build", "audit", "render"):
        p = subs.add_parser(name)
        p.add_argument("input")
        if name == "render":
            p.add_argument("--dir", required=True)
        else:
            p.add_argument("--out", required=True)
        if name == "audit":
            p.add_argument("--plan")
    a = parser.parse_args()
    try:
        if a.command == "inspect":
            data = inspect(a.input)
            write(a.out, data)
        elif a.command == "build":
            data = build(a.input, a.out)
        elif a.command == "audit":
            data = audit(a.input, a.plan)
            write(a.out, data)
            if not data["structural_pass"]:
                print(json.dumps(data, ensure_ascii=False))
                return 2
        else:
            data = render(a.input, a.dir)
            if not data["pdf"]:
                print(json.dumps(data, ensure_ascii=False))
                return 2
        print(json.dumps({"command": a.command, "status": "ok", "details": data if a.command in ("build", "render") else a.out}, ensure_ascii=False))
        return 0
    except Exception as e:
        print(json.dumps({"command": a.command, "status": "execution_failure", "error": str(e)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
