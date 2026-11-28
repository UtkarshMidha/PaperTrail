"""File an accusation from a JSON file, after local validation. Logs every attempt to data/<ds>/accusations.jsonl.

Usage: python scripts/accuse.py <practice|final> <accusation.json> [--confirm-final]
JSON: {"name", "employee_id", "transaction_ids": [...], "document_ids": [...], "reasoning"}
Final accusations need --confirm-final: a wrong one counts against the team.
"""
import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from pbc import _req

ds, path = sys.argv[1], sys.argv[2]
assert ds in ("practice", "final")
if ds == "final" and "--confirm-final" not in sys.argv:
    sys.exit("refusing to accuse on final without --confirm-final")
a = json.loads(Path(path).read_text(encoding="utf-8"))
received = {d["document_id"] for p in (ROOT / "data" / ds / "pbc").glob("*.json") for d in json.loads(p.read_text())["documents"]}
errors = []
if not a.get("name") or not a.get("employee_id"):
    errors.append("name and employee_id are both required")
if not 1 <= len(a.get("transaction_ids", [])) <= 100:
    errors.append("transaction_ids: 1 to 100")
if not 1 <= len(a.get("document_ids", [])) <= 20:
    errors.append("document_ids: 1 to 20")
missing = [d for d in a.get("document_ids", []) if d not in received]
if missing:
    errors.append(f"documents not received by this team: {missing}")
if not 50 <= len(a.get("reasoning", "")) <= 4000:
    errors.append(f"reasoning must be 50-4000 chars (is {len(a.get('reasoning', ''))})")
if errors:
    sys.exit("NOT SENT: " + "; ".join(errors))
key = "acc-" + hashlib.sha256(json.dumps(a, sort_keys=True).encode()).hexdigest()[:40]
r = _req("POST", f"/api/{ds}/accuse", a, key)
with open(ROOT / "data" / ds / "accusations.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({"request": a, "response": r}) + "\n")
print(json.dumps(r, indent=1))
