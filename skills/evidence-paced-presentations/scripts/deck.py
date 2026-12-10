#!/usr/bin/env python3
"""Inspect or edit a real PPTX. Never generates scientific facts or fake previews."""
import argparse
import json
from pathlib import Path


def load_library():
    try:
        from pptx import Presentation
        from pptx.util import Inches, Pt
        from pptx.dml.color import RGBColor
        return Presentation, Inches, Pt, RGBColor
    except ImportError as exc:
        raise SystemExit("python-pptx>=1.0,<2 is required for deck.py; use an installed alternative if unavailable") from exc


def layouts(prs):
    return [(mi, li, layout) for mi, master in enumerate(prs.slide_masters)
            for li, layout in enumerate(master.slide_layouts)]


def inspect_deck(path):
    Presentation, _, _, _ = load_library()
    prs = Presentation(path)
    result = {"path": str(path), "size_inches": [prs.slide_width/914400, prs.slide_height/914400],
              "layouts": [], "slides": []}
    for index, (mi, li, layout) in enumerate(layouts(prs)):
        result["layouts"].append({"index": index, "master": mi, "local_index": li,
            "name": layout.name, "placeholders": [
                {"idx": s.placeholder_format.idx, "name": s.name,
                 "type": str(s.placeholder_format.type),
                 "box": [v/914400 for v in (s.left, s.top, s.width, s.height)]}
                for s in layout.placeholders]})
    def shape_info(s):
        d = {"shape_id": s.shape_id, "name": s.name, "type": str(s.shape_type),
             "box": [v/914400 for v in (s.left, s.top, s.width, s.height)]}
        if s.is_placeholder:
            d["placeholder_idx"] = s.placeholder_format.idx
        if s.has_text_frame:
            d["text"] = s.text
            d["fonts"] = sorted({r.font.name for p in s.text_frame.paragraphs
                                  for r in p.runs if r.font.name})
        if s.has_table:
            d["table"] = [[c.text for c in row.cells] for row in s.table.rows]
        if s.has_chart:
            d["chart_type"] = str(s.chart.chart_type)
        if hasattr(s, "shapes"):
            d["children"] = [shape_info(c) for c in s.shapes]
        return d
    for i, slide in enumerate(prs.slides, 1):
        result["slides"].append({"slide": i, "layout": slide.slide_layout.name,
            "shapes": [shape_info(s) for s in slide.shapes],
            "notes": slide.notes_slide.notes_text_frame.text if slide.has_notes_slide
                     and slide.notes_slide.notes_text_frame is not None else ""})
    return result


def fill(shape, text):
    """Preserve paragraph properties and a representative run's styling."""
    if not shape.has_text_frame:
        raise ValueError(f"Shape {shape.shape_id} is not editable text")
    from copy import deepcopy
    tf = shape.text_frame
    p0 = tf.paragraphs[0]
    ppr = deepcopy(p0._p.pPr) if p0._p.pPr is not None else None
    rpr = deepcopy(p0.runs[0]._r.rPr) if p0.runs and p0.runs[0]._r.rPr is not None else None
    tf.clear()
    for i, line in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if ppr is not None:
            if p._p.pPr is not None:
                p._p.remove(p._p.pPr)
            p._p.insert(0, deepcopy(ppr))
        run = p.add_run()
        run.text = line
        if rpr is not None:
            run._r.insert(0, deepcopy(rpr))


def find_shape(shapes, shape_id):
    for shape in shapes:
        if shape.shape_id == shape_id:
            return shape
        if hasattr(shape, "shapes"):
            found = find_shape(shape.shapes, shape_id)
            if found is not None:
                return found
    return None


def build(plan_path, output):
    Presentation, Inches, Pt, RGBColor = load_library()
    plan_path = Path(plan_path).resolve()
    p = json.loads(plan_path.read_text(encoding="utf-8-sig"))
    def asset(path):
        value = Path(path)
        return value if value.is_absolute() else plan_path.parent/value
    mode = p.get("mode")
    if mode not in ("create", "adapt"):
        raise ValueError("mode must be create or adapt")
    source = asset(p["template"] if mode == "create" else p["starting_deck"])
    if source.resolve() == Path(output).resolve():
        raise ValueError("Output must not overwrite the input template/starting deck")
    prs = Presentation(source)
    records = p["slides"]
    if mode == "create":
        for sid in list(prs.slides._sldIdLst):
            prs.part.drop_rel(sid.rId)
            prs.slides._sldIdLst.remove(sid)
        choices = layouts(prs)
        for record in records:
            index = record["layout"]
            if not isinstance(index, int) or not 0 <= index < len(choices):
                raise ValueError(f"Invalid actual-template layout index: {index}")
            prs.slides.add_slide(choices[index][2])
    else:
        count = len(prs.slides)
        order = p.get("slide_order", list(range(1, count+1)))
        if not order or len(set(order)) != len(order) or any(
                not isinstance(i, int) or not 1 <= i <= count for i in order):
            raise ValueError("slide_order must contain unique valid original slide numbers")
        if [r.get("source_slide") for r in records] != order:
            raise ValueError("Provide one plan entry per retained slide, in slide_order")
        old = list(prs.slides._sldIdLst)
        for sid in old:
            prs.slides._sldIdLst.remove(sid)
        for i in order:
            prs.slides._sldIdLst.append(old[i-1])
        for i, sid in enumerate(old, 1):
            if i not in order:
                prs.part.drop_rel(sid.rId)
    target = Path(output)
    target.parent.mkdir(parents=True, exist_ok=True)
    prs.save(target)  # Retain honest intermediate source if a later operation fails.
    for slide, record in zip(prs.slides, records):
        if "title" in record:
            if slide.shapes.title is None:
                raise ValueError("No title placeholder; use an explicit textbox/replacement")
            fill(slide.shapes.title, record["title"])
        if "body" in record:
            if "body_placeholder" not in record:
                raise ValueError("body_placeholder must be selected from inspection")
            fill(slide.placeholders[record["body_placeholder"]], record["body"])
        for replacement in record.get("replacements", []):
            shape = find_shape(slide.shapes, replacement["shape_id"])
            if shape is None:
                raise ValueError(f"Missing shape {replacement['shape_id']}")
            fill(shape, replacement["text"])
        for item in record.get("textboxes", []):
            x, y, w, h = (Inches(v) for v in item["box"])
            shape = slide.shapes.add_textbox(x, y, w, h)
            shape.text_frame.word_wrap = True
            fill(shape, item["text"])
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(item.get("size", 22))
                    if item.get("font"):
                        run.font.name = item["font"]
                    if item.get("color"):
                        run.font.color.rgb = RGBColor.from_string(item["color"])
        for item in record.get("images", []):
            from PIL import Image
            path = asset(item["path"])
            with Image.open(path) as im:
                iw, ih = im.size
            x, y, w, h = item["box"]
            scale = min(w/iw, h/ih)
            pw, ph = iw*scale, ih*scale
            slide.shapes.add_picture(str(path), Inches(x+(w-pw)/2), Inches(y+(h-ph)/2),
                                     width=Inches(pw), height=Inches(ph))
        if "notes" in record:
            tf = slide.notes_slide.notes_text_frame
            if tf is None:
                raise ValueError("Template has no notes body placeholder; add notes using native XML/tool")
            tf.text = record["notes"]
        prs.save(target)
    reopened = Presentation(target)
    if len(reopened.slides) != len(records):
        raise ValueError("Saved deck slide count differs from plan")
    return {"artifact": str(target), "slides": len(records), "mode": mode,
            "rendered": False, "message": "Editable source saved and reopened; render and visually inspect next"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    inspect_parser = sub.add_parser("inspect")
    inspect_parser.add_argument("deck")
    build_parser = sub.add_parser("build")
    build_parser.add_argument("plan")
    build_parser.add_argument("output")
    args = parser.parse_args()
    result = inspect_deck(args.deck) if args.command == "inspect" else build(args.plan, args.output)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
