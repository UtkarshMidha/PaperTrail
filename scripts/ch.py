"""Minimal ClickHouse Cloud Query API client. Reads credentials from the environment or ../.env.

CLI: python scripts/ch.py "SELECT count() FROM practice.ledger"
"""
import base64, json, os, sys, time, urllib.error, urllib.request
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


def _env():
    env = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8-sig").splitlines():  # -sig: Notepad may save a BOM
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip()
    env.update({k: v for k, v in os.environ.items() if k.startswith("CLICKHOUSE_")})
    return env


def query(sql, timeout=600):
    """Run one SQL statement. Returns rows as dicts (empty list for DDL/INSERT); raises RuntimeError on error."""
    e = _env()
    auth = base64.b64encode(f"{e['CLICKHOUSE_CLOUD_API_KEY']}:{e['CLICKHOUSE_CLOUD_API_SECRET']}".encode()).decode()
    url = f"https://queries.clickhouse.cloud/service/{e['CLICKHOUSE_SERVICE_ID']}/run?format=JSONEachRow"
    req = urllib.request.Request(url, data=json.dumps({"sql": sql}).encode(), method="POST",
                                 headers={"Authorization": f"Basic {auth}", "Content-Type": "application/json"})
    for attempt in range(4):  # an idle ClickHouse Cloud service sleeps; the first queries fail while it wakes up
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                body = r.read().decode()
            break
        except urllib.error.HTTPError as err:
            if err.code < 500 or attempt == 3:
                raise RuntimeError(f"HTTP {err.code}: {err.read().decode()[:1000]}") from None
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt == 3:
                raise
        time.sleep(10 * (attempt + 1))
    if not body.lstrip().startswith("{"):  # INSERT/DDL replies are not JSON rows
        return []
    return [json.loads(line) for line in body.splitlines() if line.strip()]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for row in query(sys.argv[1]):
        print(json.dumps(row, ensure_ascii=False))
