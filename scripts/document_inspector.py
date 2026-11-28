#!/usr/bin/env python3
"""Create a page-aware manifest; it extracts text and never summarizes it."""
import argparse, json, re, sys, unicodedata
from pathlib import Path

SECTION = re.compile(r"^(?:#{1,6}\s+)?(?:\d+(?:\.\d+)*\s+)?(abstract|introduction|background|methods?|materials? and methods?|results?|discussion|conclusions?|references|supplementary(?: information| materials?)?|star\s*methods|method\s*details|key\s*resources\s*table|resource\s*availability|quantification and statistical analysis)$", re.I)
FIGURE = re.compile(r"^(?:figure|fig\.)\s*\d+", re.I)
TABLE = re.compile(r"^table\s*\d+", re.I)
# Keep this source-character map separate from str.translate's ordinal-key map.
LIGATURE_REPLACEMENTS = {"ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl", "ﬅ": "st", "ﬆ": "st"}
LIGATURES = str.maketrans(LIGATURE_REPLACEMENTS)

def normalise_text(text):
    """Only replace unambiguous typographic ligatures; retain uncertain characters."""
    counts = {source: text.count(source) for source in LIGATURE_REPLACEMENTS if source in text}
    result = text.translate(LIGATURES)
    suspicious = sorted({f"U+{ord(ch):04X}" for ch in result
                         if ch == "\ufffd" or (unicodedata.category(ch) in {"Cc", "Cf"} and ch not in "\n\r\t")})
    warnings = (["unresolved_unicode_characters: " + ", ".join(suspicious)] if suspicious else [])
    return result, {"ligatures_normalized": counts, "unresolved_codepoints": suspicious}, warnings

def read(path):
    ext = path.suffix.lower()
    if ext in ('.txt', '.md'): return path.read_text(encoding='utf-8'), []
    if ext == '.docx':
        try:
            from docx import Document
            return '\n'.join(p.text for p in Document(path).paragraphs), []
        except ImportError: return '', ['material_unreadable: install python-docx for DOCX']
    if ext == '.pdf':
        try:
            from pypdf import PdfReader
            reader = PdfReader(path)
            if reader.is_encrypted: return '', ['material_unreadable: encrypted PDF']
            pages = [p.extract_text() or '' for p in reader.pages]
            return '\n\n'.join(f'[[PDF_PAGE:{i+1}]]\n{x}' for i,x in enumerate(pages)), ([] if any(pages) else ['parse_failed: no extractable PDF text; OCR required'])
        except ImportError: return '', ['material_unreadable: install pypdf for PDF']
        except Exception as e: return '', [f'parse_failed: {type(e).__name__}']
    return '', [f'material_unreadable: unsupported extension {ext}']

def clean_heading(line):
    return re.sub(r"\s+", " ", re.sub(r"^(?:#{1,6}\s+|\d+(?:\.\d+)*\s+)", "", line.strip())).strip()

def is_navigation(line):
    return bool(re.match(r"^[•○▪◦]\s*", line.strip()))

def is_likely_subheading(line):
    candidate = clean_heading(line)
    if not candidate or len(candidate) > 180 or candidate.endswith((".", ";", ":")):
        return False
    words = candidate.split()
    if not 3 <= len(words) <= 22 or re.search(r"\b(is|are|were|was|with|from|by|for|to|and)\b", candidate, re.I):
        return False
    starts = sum(word[:1].isupper() or word[:1].isdigit() or word[:1] in "(" for word in words)
    return starts / len(words) >= 0.65

def section_candidate(line, is_markdown):
    if is_navigation(line):
        return None
    candidate = clean_heading(line)
    if SECTION.fullmatch(line.strip()):
        return candidate, 1
    # Markdown heading syntax is author-supplied structure and is therefore reliable.
    if is_markdown and re.match(r"^#{1,6}\s+\S", line.strip()):
        return candidate, len(line) - len(line.lstrip("#"))
    # Plain PDF extraction loses font/position information. Treating title-case lines as
    # headings produced false positives from running headers, author blocks and references.
    # Keep PDF detection restricted to explicit, whole-line scholarly section labels; agents
    # may still use page/line locators to discuss unclassified source text.
    return None

def page_at(lines, index):
    page = 1
    for line in lines[:index]:
        marker = re.fullmatch(r"\[\[PDF_PAGE:(\d+)\]\]", line.strip())
        if marker: page = int(marker.group(1))
    return page

def full_figure_caption(lines, start):
    """Keep source lines so a display truncation never discards caption content."""
    collected = [lines[start].strip()]
    end = start
    for i in range(start + 1, min(len(lines), start + 16)):
        line = lines[i].strip()
        previous = lines[i - 1].strip()
        if not line or re.fullmatch(r"\[\[PDF_PAGE:\d+\]\]", line) or FIGURE.match(line) or TABLE.match(line): break
        if line.startswith("Trends in Biotechnology") or SECTION.fullmatch(line): break
        if "Abbreviations:" in previous or "Abbreviation:" in previous or "Created with BioRender" in previous:
            break
        if previous.endswith((".", ")")) and is_likely_subheading(line): break
        collected.append(line); end = i
    return " ".join(collected), end

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('input'); ap.add_argument('--output-dir', required=True); args=ap.parse_args()
    src=Path(args.input); out=Path(args.output_dir); out.mkdir(parents=True, exist_ok=True)
    raw_text,warnings=read(src) if src.exists() else ('', ['material_missing: input path does not exist'])
    text, normalisation, unicode_warnings = normalise_text(raw_text)
    warnings.extend(unicode_warnings)
    normalized=out/(src.stem+'.normalized.txt'); normalized.write_text(text,encoding='utf-8')
    headings=[]; figures=[]; tables=[]; lines=text.splitlines(); page=1; seen_sections=set()
    for n,line in enumerate(lines,1):
        m=re.match(r'\[\[PDF_PAGE:(\d+)\]\]',line)
        if m: page=int(m.group(1)); continue
        candidate=section_candidate(line, src.suffix.lower() in ('.md', '.markdown'))
        if candidate:
            heading, level=candidate; key=(heading.casefold(), page)
            if key not in seen_sections:
                headings.append({'heading':heading,'level':level,'line':n,'normalized_line_start':n,'page_number':page,'locator':f'[[PDF_PAGE:{page}]], normalized line {n}'})
                seen_sections.add(key)
        if FIGURE.match(line.strip()):
            caption,end=full_figure_caption(lines,n-1); figure_id=re.match(r'(?:figure|fig\.)\s*(\d+)', line.strip(), re.I).group(1)
            figures.append({'figure_id':f'Figure {figure_id}','label':caption,'display_label':caption[:180] + ('…' if len(caption)>180 else ''),'caption':caption,'caption_line_start':n,'caption_line_end':end+1,'page_number':page,'panel_ids':sorted(set(re.findall(r'\(([A-Z])\)', caption)))})
        if TABLE.match(line.strip()): tables.append({'label':line.strip(),'line':n,'normalized_line_start':n,'page_number':page})
    manifest={'input_file':str(src),'document_type':src.suffix.lower().lstrip('.'),'text_available':bool(text.strip()),'warnings':warnings,'normalization':normalisation,'pages_detected':max([page,1]),'sections':headings,'figures':figures,'tables':tables,'table_detection':{'status':'not_reliably_supported_for_pdf_layouts' if src.suffix.lower()=='.pdf' else 'text_label_only','message':'PDF table cells/layout are not extracted or verified; an empty tables array does not establish that the document has no tables.','detected_labels':len(tables)},'normalised_text':str(normalized)}
    (out/(src.stem+'.manifest.json')).write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(manifest,ensure_ascii=False,indent=2))
    return 0 if not warnings else 2
if __name__=='__main__': sys.exit(main())
