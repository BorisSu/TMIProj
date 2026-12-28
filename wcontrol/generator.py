#!/usr/bin/env python3
"""
Number generator. The clock of the system.
Draws three numbers, invokes the Worker, then waits for
completed (from the sender bank) or DENY (from the Supervisor).
Knows nothing about balances or rules.
"""

from __future__ import annotations

import random

from protocol import recv, send


def run(steps: int, seed: int | None = None) -> None:
    if seed is not None:
        random.seed(seed)
    for step in range(1, steps + 1):
        i = random.randint(0, 29)
        j = random.randint(0, 29)
        while j == i:
            j = random.randint(0, 29)
        amount = random.randint(1, 50)
        send("worker", {"type": "numbers", "step": step, "i": i, "j": j, "amount": amount})
        reply = recv("generator")
        kind = reply.get("type")
        if kind not in ("completed", "DENY"):
            raise RuntimeError(f"generator expected completed or DENY, got {reply}")
