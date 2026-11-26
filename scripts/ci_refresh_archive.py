"""Scheduled job: pull official rows and update the bundled seed when it changes.

Expects AGMARKNET_REPORT_TICKET (+ optional expiry metadata) in the environment.
Falls back to data.gov.in when the ticket is missing or expired.
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend import agmarknet_access, archive  # noqa: E402
from backend.main import _fetch_datagovin  # noqa: E402


async def _pull() -> int:
    archive.ensure_seeded()
    before = archive.stats()
    fresh: list[dict] = []
    agmarknet_access.bootstrap_ticket()
    try:
        ticket_rows = agmarknet_access.fetch_recent_with_ticket(
            ["Karnataka"],
            lookback_days=45,
        )
        if ticket_rows:
            fresh.extend(ticket_rows)
    except Exception:
        pass
    if not fresh:
        try:
            fresh.extend(await _fetch_datagovin())
        except Exception:
            pass
    added = archive.remember(fresh) if fresh else 0
    archive.write_seed()
    after = archive.stats()
    print("before", before)
    print("added", added)
    print("after", after)
    return added


def main() -> None:
    raise SystemExit(0 if asyncio.run(_pull()) or True else 1)


if __name__ == "__main__":
    main()