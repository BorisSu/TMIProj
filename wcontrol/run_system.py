#!/usr/bin/env python3
"""
Start the complete process.

  generator  -> numbers -> worker -> proposal -> supervisor
  supervisor -> T runner -> OK / DENY
  OK   -> receiver bank -> sender bank -> completed -> generator
  DENY -> generator
"""

from __future__ import annotations

import sys
import threading
from pathlib import Path

from banks.emulator import serve as bank_serve
from generator import run as generate
from protocol import reset, send
from supervisor_engine import serve as supervise
from worker_process import serve as work

ROOT = Path(__file__).resolve().parent


def main() -> None:
    steps = 20
    if len(sys.argv) > 1:
        try:
            steps = int(sys.argv[1])
        except ValueError:
            steps = 20

    run_dir = reset()
    for stale in ("state/control_state.json", "state/bank_ledgers.json", "state/last_sender.txt"):
        p = ROOT / stale
        if p.exists():
            p.unlink()
    (ROOT / "regressions").mkdir(exist_ok=True)
    (ROOT / "protocol").mkdir(exist_ok=True)

    threads = [
        threading.Thread(target=work, args=(steps,), name="worker"),
        threading.Thread(target=supervise, args=(steps,), name="supervisor"),
    ]
    for bank in "ABCDE":
        threads.append(threading.Thread(target=bank_serve, args=(bank, steps * 4), name=f"bank_{bank}"))
    for t in threads:
        t.daemon = True
        t.start()

    generate(steps)
    print(f"\ndone: {steps} steps")
    print(f"protocol: {run_dir.resolve()}")

    for t in threads:
        send(t.name if t.name.startswith("bank_") else t.name.replace("bank_", ""), {"type": "stop"})
    send("worker", {"type": "stop"})
    send("supervisor", {"type": "stop"})
    for bank in "ABCDE":
        send(f"bank_{bank}", {"type": "stop"})


if __name__ == "__main__":
    main()
