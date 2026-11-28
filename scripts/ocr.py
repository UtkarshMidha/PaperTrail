"""Read image-only documents (JPG/PNG receipts, scanned PDFs) with Gemini -> data/<ds>/ocr/<document_id>.txt.

Usage: python scripts/ocr.py <practice|final> [document_id ...] [--kinds expense_receipt,supplier_invoice]
Key: GEMINI_API_KEY in .env (git-ignored). Two different models read every document; the text is kept only when
both report exactly the same amounts, so no accusation rests on one model misreading a number. Disagreements go to
<document_id>.disagree.txt for a person to look at and are never used by rules.py (which reads data/<ds>/ocr/ first).
Costs no PBC units: Gemini is outside the Cortea API.
"""
import base64, json, os, re, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = ("gemini-flash-latest", "gemini-pro-latest")
PROMPT = ("Transcribe this document exactly as plain text. One line per field as 'Label | Value' (for example 'Receipt No. | R123', "
          "'Total | USD 12.34'). Table rows: one line per row, cells separated by ' | '. Copy every number, date and currency code exactly "
          "as printed; do not compute, correct or summarise anything. Output only the transcription.")
AMOUNT = re.compile(r"\d[\d,]*\.\d{2}\b")


def key():
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"]
    for line in (ROOT / ".env").read_text().splitlines():
        if line.startswith("GEMINI_API_KEY="):
            return line.split("=", 1)[1].strip()
    sys.exit("GEMINI_API_KEY missing: add it to .env")


def ask(model, images):
    parts = [{"inline_data": {"mime_type": m, "data": base64.b64encode(b).decode()}} for b, m in images] + [{"text": PROMPT}]
    body = json.dumps({"contents": [{"role": "user", "parts": parts}], "generationConfig": {"temperature": 0}}).encode()
    for attempt in range(6):
        req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", body,
                                     {"Content-Type": "application/json", "x-goog-api-key": KEY})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                j = json.loads(r.read())
            return "".join(p.get("text", "") for p in j["candidates"][0]["content"]["parts"]).strip()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 503) or attempt == 5:
                raise
            time.sleep(int(e.headers.get("Retry-After") or 5 * 2 ** attempt))
        except (urllib.error.URLError, TimeoutError, KeyError):
            if attempt == 5:
                raise
            time.sleep(5 * 2 ** attempt)


def images(path):
    if path.suffix.lower() == ".pdf":
        import fitz
        with fitz.open(path) as pdf:
            return [(pg.get_pixmap(dpi=150).tobytes("png"), "image/png") for pg in pdf]
    return [(path.read_bytes(), {".png": "image/png"}.get(path.suffix.lower(), "image/jpeg"))]


def read_one(ds, did, path):
    out = ROOT / "data" / ds / "ocr"
    imgs = images(path)
    a, b = (ask(m, imgs) for m in MODELS)
    if sorted(AMOUNT.findall(a)) == sorted(AMOUNT.findall(b)) and AMOUNT.findall(a):
        (out / f"{did}.txt").write_text(f"[OCR: {MODELS[0]} and {MODELS[1]} agree on every amount]\n{a}\n", encoding="utf-8")
        return "agree"
    (out / f"{did}.disagree.txt").write_text(f"=== {MODELS[0]}\n{a}\n=== {MODELS[1]}\n{b}\n", encoding="utf-8")
    return "DISAGREE"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ds, args = sys.argv[1], sys.argv[2:]
    kinds = None
    if "--kinds" in args:
        i = args.index("--kinds"); kinds = tuple(args[i + 1].split(",")); del args[i:i + 2]
    KEY = key()
    D = ROOT / "data" / ds
    (D / "ocr").mkdir(exist_ok=True)
    names = {d["document_id"]: d["filename"] for p in (D / "pbc").glob("*.json") for d in json.loads(p.read_text())["documents"]}
    todo = []
    for did in (args or names):
        t = D / "docs_text" / f"{did}.txt"
        src = next((D / "docs").glob(f"{did}.*"), None)
        if not src or not t.exists() or (D / "ocr" / f"{did}.txt").exists():
            continue
        if not t.read_text(encoding="utf-8")[:20].startswith(("[scanned", "[.")):
            continue  # has a text layer already
        if kinds and not names.get(did, "").startswith(kinds):
            continue
        todo.append((did, src))
    print(f"{len(todo)} image-only documents to read with {MODELS}")
    with ThreadPoolExecutor(6) as pool:
        for (did, src), res in zip(todo, pool.map(lambda x: read_one(ds, *x), todo)):
            print(f"  {res:8s} {did} {names.get(did, '')}")
