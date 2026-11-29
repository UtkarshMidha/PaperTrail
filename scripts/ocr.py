"""Read image-only documents (JPG/PNG receipts, scanned PDFs) with Gemini -> data/<ds>/ocr/<document_id>.txt.

Usage: python scripts/ocr.py <ds> [document_id ...] [--kinds expense_receipt,...]   first pass: cheapest model, one read
       python scripts/ocr.py <ds> --confirm                                       second opinion for scans a RED finding cites
       python scripts/ocr.py <ds> --eval <model>                                  accuracy + tokens of a model vs confirmed readings
Measured on practice: gemini-3.5-flash-lite alone matched 89/89 scans (every amount) at ~1.2k tokens / $0.00015 per scan.
So every scan is read once by the cheapest model, and only the scans a verdict depends on get an independent second
read (2 of 3 must agree, the larger model breaks a tie). A scan that fails confirmation is withdrawn (.disagree.txt)
and never used by rules.py; review.py will not accept a case resting on an unconfirmed scan. 0 PBC units.
"""
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from llm import ROUTES, generate, image_part

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / os.environ.get("PT_DATA", "data")  # PT_DATA=data_demo keeps exploration apart from the scored cache
PROMPT = ("Transcribe this document exactly as plain text. One line per field as 'Label | Value' (for example 'Receipt No. | R123', "
          "'Total | USD 12.34'). Table rows: one line per row, cells separated by ' | '. Copy every number, date and currency code exactly "
          "as printed; do not compute, correct or summarise anything. Output only the transcription.")
AMOUNT = re.compile(r"\d[\d,]*\.\d{2}\b")
amounts = lambda t: sorted(AMOUNT.findall(t))
SMALL, MID, BIG = ROUTES["ocr"]


def images(path):
    if path.suffix.lower() == ".pdf":
        import pymupdf as fitz
        with fitz.open(path) as pdf:
            return [image_part(pg.get_pixmap(dpi=150).tobytes("png"), "image/png") for pg in pdf]
    return [image_part(path.read_bytes(), {".png": "image/png"}.get(path.suffix.lower(), "image/jpeg"))]


def first_read(ds, did, path):
    out = DATA / ds / "ocr"
    a = generate(ds, SMALL, images(path) + [{"text": PROMPT}], "ocr", did)
    if not amounts(a):
        (out / f"{did}.disagree.txt").write_text(f"=== {SMALL} (no amounts found)\n{a}\n", encoding="utf-8")
        return "no amounts"
    (out / f"{did}.txt").write_text(f"[OCR: {SMALL} single read]\n{a}\n", encoding="utf-8")
    return "read"


def confirm(ds, did, path):
    out = DATA / ds / "ocr"
    f = out / f"{did}.txt"
    first = f.read_text(encoding="utf-8").split("\n", 1)[1]
    parts = images(path) + [{"text": PROMPT}]
    b = generate(ds, MID, parts, "ocr-confirm", did)
    if amounts(b) == amounts(first):
        f.write_text(f"[OCR: {SMALL} and {MID} agree on every amount]\n{first}", encoding="utf-8")
        return "confirmed"
    c = generate(ds, BIG, parts, "ocr-tiebreak", did)
    for text, who in ((first, SMALL), (b, MID)):
        if amounts(c) == amounts(text):
            f.write_text(f"[OCR: {who} and {BIG} agree on every amount]\n{text}", encoding="utf-8")
            return "tiebreak"
    (out / f"{did}.disagree.txt").write_text(f"=== {SMALL}\n{first}\n=== {MID}\n{b}\n=== {BIG}\n{c}\n", encoding="utf-8")
    f.unlink()  # withdrawn: no rule may use a reading the models do not agree on
    return "WITHDRAWN"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ds, args = sys.argv[1], sys.argv[2:]
    D = DATA / ds
    (D / "ocr").mkdir(exist_ok=True)
    src = lambda did: next((D / "docs").glob(f"{did}.*"), None)
    pool = ThreadPoolExecutor(int(os.environ.get("OCR_WORKERS", "12")))  # measured: 89 scans in 13 s, no 429s
    if args[:1] == ["--eval"]:
        model, done = args[1], [f for f in sorted((D / "ocr").glob("doc-*.txt")) if "agree" in f.read_text(encoding="utf-8")[:120]]
        ok = list(pool.map(lambda f: amounts(generate(ds, model, images(src(f.stem)) + [{"text": PROMPT}], "ocr-eval", f.stem))
                           == amounts(f.read_text(encoding="utf-8")), done))
        rows = [json.loads(l) for l in (D / "runlog.jsonl").open(encoding="utf-8") if '"ocr-eval"' in l and f'"{model}"' in l][-len(done):]
        sys.exit(print(f"{model}: {sum(ok)}/{len(ok)} scans with every amount identical; "
                       f"{sum(r['tokens_in'] + r['tokens_out'] for r in rows) / max(1, len(rows)):.0f} tokens and "
                       f"${sum(r['usd'] for r in rows) / max(1, len(rows)):.6f} per scan"))
    if args[:1] == ["--confirm"]:  # scans cited by RED findings that only had one read
        cited = {d for p in json.loads((D / "findings.json").read_text(encoding="utf-8")) for f in p["findings"] if f["level"] == "RED" for d in f["documents"]}
        todo = [d for d in sorted(cited) if (D / "ocr" / f"{d}.txt").exists() and "single read" in (D / "ocr" / f"{d}.txt").read_text(encoding="utf-8")[:80]]
        print(f"{len(todo)} single-read scans behind RED findings to confirm")
        for d, res in zip(todo, pool.map(lambda d: confirm(ds, d, src(d)), todo)):
            print(f"  {res:9s} {d}")
        sys.exit()
    kinds = None
    if "--kinds" in args:
        i = args.index("--kinds"); kinds = tuple(args[i + 1].split(",")); del args[i:i + 2]
    names = {d["document_id"]: d["filename"] for p in (D / "pbc").glob("*.json") for d in json.loads(p.read_text())["documents"]}
    todo = []
    for did in (args or names):
        t, s = D / "docs_text" / f"{did}.txt", src(did)
        if not s or not t.exists() or (D / "ocr" / f"{did}.txt").exists() or (D / "ocr" / f"{did}.disagree.txt").exists():
            continue
        if not t.read_text(encoding="utf-8")[:20].startswith(("[scanned", "[.")):
            continue  # has a text layer: code reads it, 0 tokens
        if kinds and not names.get(did, "").startswith(kinds):
            continue
        todo.append((did, s))
    print(f"{len(todo)} image-only documents: first read with {SMALL}")
    for (did, _), res in zip(todo, pool.map(lambda x: first_read(ds, *x), todo)):
        print(f"  {res:10s} {did} {names.get(did, '')}")
