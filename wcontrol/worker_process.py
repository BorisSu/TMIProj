#!/usr/bin/env python3
"""
Worker. Sees only the three numbers. Emits a T proposal over the protocol.
Does not read state, banks, or the specification.
"""

from __future__ import annotations

from protocol import recv, send

NAMES = [
    "alice", "bob", "carol", "david", "eve", "frank",
    "grace", "heidi", "ivan", "judy", "karl", "laura",
    "mallory", "niaj", "olivia", "peggy", "quentin", "ruth",
    "sybil", "trent", "ursula", "victor", "wendy", "xavier",
    "yvonne", "zach", "aaron", "bella", "caleb", "diana",
]


def serve(steps: int) -> None:
    for _ in range(steps):
        msg = recv("worker")
        if msg.get("type") == "stop":
            return
        i, j, amount = msg["i"], msg["j"], msg["amount"]
        src, dst = NAMES[i], NAMES[j]
        proposal = f"#supervise_transfer({src}, {dst}, {amount});"
        send("supervisor", {
            "type": "proposal",
            "step": msg["step"],
            "text": proposal,
            "from": src,
            "to": dst,
            "amount": amount,
        })
