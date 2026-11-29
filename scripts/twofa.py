"""Second factor before a final accusation (Vonage Verify v2): a code to the lead auditor's phone.

.env: VONAGE_API_KEY, VONAGE_API_SECRET, VONAGE_TO (E.164, e.g. +4915112345678), optional VONAGE_CHANNEL (sms|whatsapp|voice).
Usage: python scripts/twofa.py test      (sends a code and checks it: proves the setup works)
accuse.py and the UI call start() / check(); without the keys they fall back to the typed --confirm-final.
"""
import base64, json, sys, urllib.error, urllib.request
from llm import env

API = "https://api.nexmo.com/v2/verify"


def configured():
    return all(env(k) for k in ("VONAGE_API_KEY", "VONAGE_API_SECRET", "VONAGE_TO"))


def _call(url, body):
    auth = base64.b64encode(f"{env('VONAGE_API_KEY')}:{env('VONAGE_API_SECRET')}".encode()).decode()
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", "Authorization": f"Basic {auth}"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def start(purpose="PaperTrail accusation", to=None):
    """Send a code (to the given phone, default VONAGE_TO); returns the request_id."""
    s, j = _call(API, {"brand": "PaperTrail", "code_length": 6,
                       "workflow": [{"channel": env("VONAGE_CHANNEL", "sms"), "to": (to or env("VONAGE_TO")).lstrip("+")}]})
    if s not in (200, 202):
        raise RuntimeError(f"Vonage Verify start failed ({s}): {j.get('title') or j}")
    return j["request_id"]


def check(request_id, code):
    s, j = _call(f"{API}/{request_id}", {"code": code.strip()})
    return s == 200 and j.get("status") == "completed"


if __name__ == "__main__" and sys.argv[1:] == ["test"]:
    if not configured():
        sys.exit("set VONAGE_API_KEY, VONAGE_API_SECRET and VONAGE_TO in .env")
    rid = start()
    print("code sent; request", rid)
    print("verified" if check(rid, input("code: ")) else "WRONG CODE")
