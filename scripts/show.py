"""Print the extracted text of every cached document for ledger entries (skips kinds given with -x).

Usage: python scripts/show.py <practice|final> <ENTRY> [<ENTRY> ...] [-x kind1,kind2] [-k kind1,kind2]
  -x  skip document kinds (filename prefix), e.g. -x bank_statement,registry_extract
  -k  keep only these kinds
"""
import json, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
ds, args = sys.argv[1], sys.argv[2:]
skip = keep = set()
if "-x" in args:
    i = args.index("-x"); skip = set(args[i + 1].split(",")); del args[i:i + 2]
if "-k" in args:
    i = args.index("-k"); keep = set(args[i + 1].split(",")); del args[i:i + 2]
for e in args:
    j = json.loads((ROOT / "data" / ds / "pbc" / f"{e}.json").read_text())
    print(f"\n######## {e}  ({len(j['documents'])} docs, unavailable: {j.get('unavailable')})")
    for d in j["documents"]:
        kind = d["filename"].split("-")[0]
        if kind in skip or (keep and kind not in keep):
            continue
        t = (ROOT / "data" / ds / "docs_text" / f"{d['document_id']}.txt").read_text(encoding="utf-8")
        lines = [l for l in t.splitlines() if l.strip() and "Synthetic challenge record" not in l]
        print(f"--- {d['filename']}  [{d['document_id']}]")
        print("\n".join(lines))
