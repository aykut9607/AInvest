"""End-to-end smoke test of the whole stack running in containers, through the Edge Gateway only.

Brings nothing up itself: start the stack first, then run this from the repo root (standard library only):

    docker compose -f docker-compose.yml -f docker-compose.apps.yml up -d --build postgres sqlserver web
    python .github/scripts/smoke.py

What it checks (each line prints PASS or FAIL; the exit code is the number of failures):
  1. every service is up behind the gateway (it waits for them, SQL Server and the migrations take a while);
  2. the demo IQ scenarios give their expected scores (infra/seed/seed_demo_users.py: register, login, profile, IQ);
  3. one user's tour of the other services: IQ latest/history, portfolio options and proposal, notifications, AI, 4.4 view;
  4. the gateway's guards: no token -> 401, someone else's id -> 403, closed endpoints -> 404 (405 for a POST on a GET route);
  5. the web app is served.
The exchange-rate call needs the internet (Frankfurter): it is reported but never fails the run.
"""

from __future__ import annotations

import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "infra" / "seed"))
import seed_demo_users as seed  # noqa: E402  (the same HTTP helpers and accounts as the local seeding)

GATEWAY = os.environ.get("SMOKE_GATEWAY", seed.GATEWAY)
WEB = os.environ.get("SMOKE_WEB", "http://localhost:5173")
WAIT_SECONDS = int(os.environ.get("SMOKE_WAIT_SECONDS", "600"))
SCENARIOS = ["demo.low@ainvest.local", "demo.medium@ainvest.local", "demo.trend@ainvest.local"]
USER = "demo.medium@ainvest.local"
OTHER_USER_ID = "00000000-0000-0000-0000-000000000001"

failures: list[str] = []


def check(name: str, ok: bool, detail: object = "") -> bool:
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail != "" and not ok else ""))
    if not ok:
        failures.append(name)
    return ok


def call(method: str, path: str, body=None, token: str | None = None):
    """seed.call, but a refused connection is a status (0) instead of an exit: the stack may still be starting."""
    try:
        return seed.call(method, path, body, token)
    except SystemExit as error:
        return 0, str(error)


def wait_until_up() -> str | None:
    """Waits until the gateway answers and every service behind it does; returns the token of USER, or None."""
    deadline = time.monotonic() + WAIT_SECONDS
    stage = "gateway"
    while time.monotonic() < deadline:
        if stage == "gateway":
            try:
                with urllib.request.urlopen(GATEWAY + "/health", timeout=5) as response:
                    if response.status == 200:
                        stage = "identity"
            except (urllib.error.URLError, OSError):
                pass
        if stage == "identity":
            status, body = call("POST", "/auth/login", {"email": "nobody@ainvest.local", "password": "Wrong12345!"})
            if status in (400, 401, 404):     # Identity answers (an unknown account), not the gateway's 502
                stage = "services"
        if stage == "services":
            status, _ = call("POST", "/auth/register", {"email": USER, "password": seed.PASSWORD})
            if status in (200, 201, 409):
                token = seed.sign_in(USER)
                user_id = seed.user_id_from(token)
                status, _ = call("PUT", f"/api/Profiles/{user_id}", seed.SCENARIOS[1][2][0], token)
                iq, _ = call("POST", f"/api/Profiles/{user_id}/calculate-iq", None, token)
                if status == 200 and iq == 200:   # Finance and IQ (after its migrations on SQL Server) answer
                    return token
        time.sleep(5)
    print(f"the stack was not up after {WAIT_SECONDS} s (last stage: {stage})")
    return None


def main() -> int:
    started = time.monotonic()
    token = wait_until_up()
    if not check("every service is up behind the gateway", token is not None):
        return 1
    print(f"      up after {time.monotonic() - started:.0f} s")

    run = subprocess.run([sys.executable, str(ROOT / "infra" / "seed" / "seed_demo_users.py"), *SCENARIOS],
                         capture_output=True, text=True, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    check("demo IQ scenarios give their expected scores", run.returncode == 0, (run.stdout + run.stderr).strip()[-600:])

    token = seed.sign_in(USER)
    uid = seed.user_id_from(token)

    status, body = call("GET", f"/api/financial-iq/{uid}/latest", token=token)
    latest = (body or {}).get("data") if isinstance(body, dict) else None
    check("IQ latest result", status == 200 and latest and "score" in latest, status)
    status, body = call("GET", f"/api/financial-iq/{uid}/history?take=5", token=token)
    check("IQ score history", status == 200 and isinstance((body or {}).get("data"), list), status)
    status, _ = call("GET", "/api/financial-iq/scoring-rules/current", token=token)
    check("IQ scoring rules", status == 200, status)

    status, body = call("GET", f"/api/portfolio/{uid}/options", token=token)
    check("portfolio options", status == 200, status)
    status, body = call("GET", f"/api/portfolio/{uid}/preferences", token=token)
    check("portfolio preferences", status in (200, 404), status)
    status, _ = call("GET", "/api/portfolio/market/view", token=token)
    check("4.4 market view", status == 200, status)

    status, body = call("GET", f"/api/notifications/{uid}/alerts", token=token)
    check("notification alerts", status == 200, status)
    status, _ = call("GET", f"/api/notifications/{uid}/forecast", token=token)
    check("notification cash forecast", status == 200, status)

    explain = {"score": latest["score"], "segment": latest["segment"], "factorBreakdown": latest["factorBreakdown"]} if latest else {}
    status, body = call("POST", "/ai/explain-financial-iq", explain, token=token)
    check("AI explains the IQ (template without a model)", status == 200 and bool((body or {}).get("explanation")), status)

    status, _ = call("GET", f"/api/Profiles/{uid}")
    check("no token -> 401", status == 401, status)
    status, _ = call("GET", f"/api/Profiles/{OTHER_USER_ID}", token=token)
    check("someone else's profile -> 403", status == 403, status)
    status, _ = call("GET", "/api/Profiles", token=token)
    check("listing every profile is closed -> 404", status == 404, status)
    # the IQ route takes GET only, so the gateway answers this POST itself (405) and never forwards it
    status, _ = call("POST", "/api/financial-iq/calculate", {}, token=token)
    check("service-to-service IQ calculate is closed -> 404/405", status in (404, 405), status)

    try:
        with urllib.request.urlopen(WEB + "/", timeout=10) as response:
            page = response.read().decode(errors="replace")
        check("web app is served", response.status == 200 and 'id="root"' in page, response.status)
    except (urllib.error.URLError, OSError) as error:
        check("web app is served", False, error)

    status, _ = call("GET", "/api/market/fx?base=USD&symbol=TRY", token=token)
    print(f"INFO  exchange rate (needs the internet, not counted): {status}")

    print(f"\n{len(failures)} failure(s)" + (": " + ", ".join(failures) if failures else ""))
    return len(failures)


if __name__ == "__main__":
    sys.exit(main())
