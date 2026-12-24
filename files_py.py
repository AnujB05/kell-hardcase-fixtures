#!/usr/bin/env python3
"""kell hard-case fixture: write one file of every common type to $KELL_OUTPUT_DIR and report what came in.

stdin: the step's inputs as JSON (kell's script contract). stdout: one JSON object.
Standard library only (python-pptx is used for the .pptx when the sandbox has it).
"""
import json
import os
import struct
import sys
import zipfile
import zlib

data = json.load(sys.stdin)
out = os.environ.get("KELL_OUTPUT_DIR", "/out")
os.makedirs(out, exist_ok=True)
topic = str(data.get("topic") or "kell hard-case suite")
made = []


def write(name, payload, mode="w"):
    with open(os.path.join(out, name), mode, **({} if "b" in mode else {"encoding": "utf-8"})) as f:
        f.write(payload)
    made.append(name)


# --- PDF: two pages of real text, hand-built (no library) -------------------------------------------------------
def pdf(pages):
    objs = ["<< /Type /Catalog /Pages 2 0 R >>", None, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    kids = []
    for lines in pages:
        text = "BT /F1 14 Tf 72 760 Td 18 TL " + " ".join(
            "(" + l.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)") + ") '" for l in lines) + " ET"
        objs.append(f"<< /Length {len(text)} >>\nstream\n{text}\nendstream")
        content = len(objs)
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents {content} 0 R "
                    "/Resources << /Font << /F1 3 0 R >> >> >>")
        kids.append(f"{len(objs)} 0 R")
    objs[1] = f"<< /Type /Pages /Kids [{' '.join(kids)}] /Count {len(kids)} >>"
    body, offsets = "%PDF-1.4\n", []
    for i, o in enumerate(objs, 1):
        offsets.append(len(body.encode("latin-1")))
        body += f"{i} 0 obj\n{o}\nendobj\n"
    xref = len(body.encode("latin-1"))
    body += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n" + "".join(f"{o:010d} 00000 n \n" for o in offsets)
    body += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n"
    return body.encode("latin-1")


write("report.pdf", pdf([[f"Hard-case report: {topic}", "Page one of two.", "Every line here is real text,",
                          "so a viewer that shows an empty page is broken."],
                         ["Page two.", "Tables, images and long lines live in the other files of this step."]]), "wb")


# --- PNG: a 240x120 gradient with a dark bar, hand-built -----------------------------------------------------------
def png(w, h):
    rows = b""
    for y in range(h):
        rows += b"\x00" + b"".join(
            bytes((20, 60, 140)) if 40 <= y < 80 and 20 <= x < 220 else bytes((x % 256, (y * 2) % 256, 200))
            for x in range(w))

    def chunk(tag, body):
        return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


write("chart.png", png(240, 120), "wb")

# --- CSV, JSON, HTML, Markdown --------------------------------------------------------------------------------------
rows = [("item", "value", "note")] + [(f"row {i}", str(i * i), "comma, inside quotes" if i == 3 else "plain")
                                       for i in range(1, 26)]
write("table.csv", "\n".join(",".join(f'"{c}"' if "," in c else c for c in r) for r in rows) + "\n")
write("data.json", json.dumps({"topic": topic, "nested": {"deep": {"deeper": {"list": list(range(50))}}},
                               "unicode": "naïve café — 日本語 — emoji ✓"}, ensure_ascii=False, indent=2))
write("page.html", f"""<!doctype html><html><head><meta charset="utf-8"><title>{topic}</title>
<style>body{{font-family:system-ui;margin:2rem}} table{{border-collapse:collapse}} td,th{{border:1px solid #999;padding:4px 8px}}</style>
</head><body><h1>Hard-case page: {topic}</h1><p>A page with a table, a script-free layout and unicode: naïve café ✓.</p>
<table><tr><th>item</th><th>value</th></tr>{''.join(f'<tr><td>row {i}</td><td>{i * i}</td></tr>' for i in range(1, 11))}</table>
</body></html>""")
write("notes.md", f"# Notes on {topic}\n\n- a list item\n- **bold**, `code`, and a [link](https://example.com)\n\n"
                  "```python\nprint('a fenced block inside a file')\n```\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n"
                  "Inline math $e^{i\\pi} + 1 = 0$.\n")

# --- DOCX: the three parts Word needs, hand-built ----------------------------------------------------------------
W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
paras = "".join(f"<w:p><w:r><w:t xml:space=\"preserve\">{t}</w:t></w:r></w:p>"
                for t in (f"Hard-case document: {topic}", "Second paragraph with unicode: naïve café ✓."))
with zipfile.ZipFile(os.path.join(out, "doc.docx"), "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
    z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
    z.writestr("word/document.xml", f'<?xml version="1.0" encoding="UTF-8"?><w:document {W}><w:body>{paras}</w:body></w:document>')
made.append("doc.docx")

# --- PPTX (python-pptx if present) -----------------------------------------------------------------------------------
pptx_note = "written"
try:
    from pptx import Presentation
    from pptx.util import Inches, Pt

    prs = Presentation()
    for title, body in ((f"Hard-case deck: {topic}", "Slide one"), ("Second slide", "With a bullet\nand another")):
        s = prs.slides.add_slide(prs.slide_layouts[1])
        s.shapes.title.text = title
        s.placeholders[1].text = body
    prs.save(os.path.join(out, "slides.pptx"))
    made.append("slides.pptx")
except Exception as exc:  # noqa: BLE001 -- the sandbox has no python-pptx: say so instead of failing
    pptx_note = f"skipped: {type(exc).__name__}: {exc}"

print(json.dumps({
    "files": made,
    "pptx": pptx_note,
    # What arrived, by type: a model's JSON answer should arrive parsed (dict/list), not as text.
    "input_types": {k: type(v).__name__ for k, v in sorted(data.items())},
    "summary": f"wrote {len(made)} files for {topic}",
}))
