"""Shared Gemini client: model routing per task, retries, and a run log of every call (tokens, model, purpose).

Routing (cheapest model that is good enough first; a bigger model only to break a tie or on conflict):
  ocr      : flash-lite and flash read independently; pro only when they disagree (2-of-3 vote)
  extract  : flash (structured JSON from one document's text)
  review   : flash (case check against the look-alike rules); pro only when flash finds a conflict
Every call appends one line to data/<ds>/runlog.jsonl, so the UI can show units and tokens per accusation.
Key: GEMINI_API_KEY in .env (git-ignored).
"""
import base64, http.client, json, os, random, sys, time, urllib.error, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / os.environ.get("PT_DATA", "data")  # PT_DATA=data_demo keeps exploration apart from the scored cache
ROUTES = {"ocr": ("gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-3.1-pro-preview"),  # pinned (the -latest aliases resolve here today)
          # review: the reasoning model reads every case; on the final a second independent Pro read must agree (a hold wins)
          "extract": ("gemini-3.8-flash",), "review": ("gemini-3.1-pro-preview", "gemini-3.1-pro-preview")}
THINK = {"ocr": "low", "ocr-tiebreak": "low", "ocr-eval": "low"}  # transcription needs no reasoning; review keeps the model default
# shortcut: approximate USD per 1M tokens (input, output) for the run log's cost column; replace with Google's price sheet
PRICE = {"gemini-3.5-flash-lite": (0.10, 0.40), "gemini-3.8-flash": (0.30, 2.50), "gemini-3.1-pro-preview": (2.00, 12.00)}


def env(name, default=""):
    """A setting from the environment or the git-ignored .env file."""
    if os.environ.get(name):
        return os.environ[name]
    f = ROOT / ".env"
    for line in (f.read_text(encoding="utf-8-sig").splitlines() if f.exists() else []):
        if line.startswith(name + "="):
            return line.split("=", 1)[1].split(" #")[0].strip()
    return default


def _key():
    return env("GEMINI_API_KEY") or sys.exit("GEMINI_API_KEY missing: add it to .env")


def log(ds, **row):
    """Append one event (a PBC unit or a model call) to data/<ds>/runlog.jsonl."""
    row = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **row}
    with (DATA / ds / "runlog.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")


def image_part(data, mime):
    return {"inline_data": {"mime_type": mime, "data": base64.b64encode(data).decode()}}


def generate(ds, model, parts, purpose, ref="", schema=None):
    """One Gemini call. parts: list of {"text": ...} / image_part(...). schema: JSON schema -> parsed dict returned."""
    cfg = {"temperature": 0}
    if THINK.get(purpose):
        cfg["thinkingConfig"] = {"thinkingLevel": THINK[purpose]}
    if schema:
        cfg.update(responseMimeType="application/json", responseSchema=schema)
    body = json.dumps({"contents": [{"role": "user", "parts": parts}], "generationConfig": cfg}).encode()
    t0, throttled = time.time(), 0
    for attempt in range(8):
        req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", body,
                                     {"Content-Type": "application/json", "x-goog-api-key": _key()})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                j = json.loads(r.read())
            break
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 503) or attempt == 7:
                raise RuntimeError(f"Gemini {model} HTTP {e.code}: {e.read().decode()[:300]}")
            throttled += e.code == 429
            time.sleep(int(e.headers.get("Retry-After") or min(20, 2 * 2 ** attempt)) + random.random())  # capped, jittered
        except (urllib.error.URLError, TimeoutError, http.client.HTTPException, ConnectionError):
            if attempt == 7:
                raise
            time.sleep(min(20, 2 * 2 ** attempt) + random.random())
    u = j.get("usageMetadata", {})
    tin, tout = u.get("promptTokenCount", 0), u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)
    pin, pout = PRICE.get(model, (0, 0))
    log(ds, kind="llm", model=model, purpose=purpose, ref=ref, tokens_in=tin, tokens_out=tout, usd=round((tin * pin + tout * pout) / 1e6, 6),
        seconds=round(time.time() - t0, 2), throttled=throttled)
    text = "".join(p.get("text", "") for p in j["candidates"][0]["content"]["parts"]).strip()
    return json.loads(text) if schema else text
