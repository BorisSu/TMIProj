#!/usr/bin/env python3
"""
Bank emulators. Outside the T system.
Each bank owns its clients' balances and only reacts to protocol messages.
"""

from __future__ import annotations

import json
import threading
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from protocol import recv, send

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "state" / "bank_ledgers.json"
_ledger_lock = threading.Lock()

CLIENTS = {
    "A": ["alice", "bob", "carol", "david", "eve", "frank"],
    "B": ["grace", "heidi", "ivan", "judy", "karl", "laura"],
    "C": ["mallory", "niaj", "olivia", "peggy", "quentin", "ruth"],
    "D": ["sybil", "trent", "ursula", "victor", "wendy", "xavier"],
    "E": ["yvonne", "zach", "aaron", "bella", "caleb", "diana"],
}
HOME = {name: bank for bank, names in CLIENTS.items() for name in names}


def load() -> dict:
    # caller holds _ledger_lock
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    if not LEDGER.exists():
        data = {bank: {name: 100 for name in names} for bank, names in CLIENTS.items()}
        LEDGER.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return data
    return json.loads(LEDGER.read_text(encoding="utf-8"))


def save(data: dict) -> None:
    try:
        LEDGER.parent.mkdir(parents=True, exist_ok=True)
        LEDGER.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except OSError:
        pass


def serve(bank: str, steps_hint: int = 1000) -> None:
    """One bank: credits its clients, then asks the sender bank to debit."""
    for _ in range(steps_hint):
        msg = recv(f"bank_{bank}")
        kind = msg.get("type")
        if kind == "stop":
            return
        if kind == "credit":
            with _ledger_lock:
                data = load()
                data[bank][msg["to"]] += msg["amount"]
                save(data)
            sender = HOME[msg["from"]]
            send(f"bank_{sender}", {
                "type": "debit",
                "step": msg["step"],
                "from": msg["from"],
                "to": msg["to"],
                "amount": msg["amount"],
            })
            send("protocol_log", {
                "type": "assertion",
                "step": msg["step"],
                "text": f"ASSERT bank {bank}: credited {msg['to']} {msg['amount']} from {msg['from']}",
            })
        elif kind == "debit":
            with _ledger_lock:
                data = load()
                data[bank][msg["from"]] -= msg["amount"]
                save(data)
            send("generator", {
                "type": "completed",
                "step": msg["step"],
                "from": msg["from"],
                "to": msg["to"],
                "amount": msg["amount"],
            })
