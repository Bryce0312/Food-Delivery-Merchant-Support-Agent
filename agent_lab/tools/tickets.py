from __future__ import annotations

import time


_COUNTER = 0


def create_ticket(payload: dict) -> dict:
    global _COUNTER
    _COUNTER += 1
    ticket_id = f"TCK-{int(time.time())}-{_COUNTER:04d}"
    return {"ticket_id": ticket_id, "payload": payload}

