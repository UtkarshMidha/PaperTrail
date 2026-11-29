"""Plain text from a Cortea document (HTML, PDF, CSV; images return a placeholder).

CLI: python scripts/doctext.py <file> [<file> ...]
"""
import sys
from pathlib import Path


def text(path):
    p = Path(path)
    ext = p.suffix.lower()
    if ext in (".html", ".htm"):
        from lxml import html
        root = html.fromstring(p.read_bytes())
        for bad in root.xpath("//script|//style"):
            bad.drop_tree()
        for br in root.xpath("//br"):
            br.tail = "\n" + (br.tail or "")
        blocks = []
        for el in root.iter("h1", "h2", "h3", "h4", "p", "li", "tr", "dt", "dd", "div", "td", "th", "caption"):
            if el.tag in ("td", "th", "div") and el.getparent() is not None and el.getparent().tag in ("tr",):
                continue
            if el.tag == "tr":
                cells = [" ".join(c.text_content().split()) for c in el.xpath("./td|./th")]
                blocks.append(" | ".join(cells))
            elif el.tag == "div":
                own = " ".join((el.text or "").split())
                if own:
                    blocks.append(own)
            elif el.tag not in ("td", "th"):
                blocks.append(" ".join(el.text_content().split()))
        out, seen = [], set()
        for b in blocks:
            if b and b not in seen:
                seen.add(b)
                out.append(b)
        return "\n".join(out)
    if ext == ".pdf":
        import pymupdf as fitz
        with fitz.open(p) as pdf:
            t = "\n".join(pg.get_text() for pg in pdf)
            pages = len(pdf)
        return t if t.strip() else f"[scanned PDF, {pages} page(s), no text layer: view it as an image]"
    if ext in (".csv", ".txt"):
        return p.read_text(encoding="utf-8-sig", errors="replace")
    return f"[{ext} file: {p.stat().st_size} bytes, view it as an image]"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for f in sys.argv[1:]:
        print(f"===== {f} =====")
        print(text(f))
