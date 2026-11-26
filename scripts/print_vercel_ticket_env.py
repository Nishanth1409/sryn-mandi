"""Print Vercel env var names/values for an active local AGMARKNET ticket."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend import agmarknet_access  # noqa: E402


def main() -> None:
    agmarknet_access.bootstrap_ticket()
    status = agmarknet_access.ticket_status()
    if not status.get("active"):
        print("No active ticket. Run: python scripts/refresh_official_archive.py")
        raise SystemExit(1)
    path = Path(__file__).resolve().parents[1] / "backend" / "data" / "agmarknet_ticket.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    token = payload.get("report_ticket") or ""
    print("Set these in Vercel → Project → Environment Variables (Production):")
    print(f"AGMARKNET_REPORT_TICKET={token}")
    if payload.get("expires_at_iso"):
        print(f"AGMARKNET_TICKET_EXPIRES={payload['expires_at_iso']}")
    print(f"AGMARKNET_TICKET_REMAINING={int(payload.get('remaining_calls') or 30)}")
    print(f"AGMARKNET_TICKET_MAX={int(payload.get('max_calls') or 30)}")


if __name__ == "__main__":
    main()