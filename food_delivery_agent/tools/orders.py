from __future__ import annotations

import json
from pathlib import Path


def get_order(order_id: str) -> dict:
    db_path = Path("data") / "orders.json"
    if not db_path.exists():
        return {"order_id": order_id, "status": "unknown", "items": []}
    db = json.loads(db_path.read_text(encoding="utf-8-sig"))
    return db.get(order_id, {"order_id": order_id, "status": "not_found", "items": []})
