#!/usr/bin/env python3
"""
Message bus. Components talk only through send/recv.

Each run has its own directory:
    protocol/run_001/
        numbers.jsonl
        proposal.jsonl
        credit.jsonl
        debit.jsonl
        completed.jsonl
        DENY.jsonl
        assertion.jsonl
Similar entries share one file.
"""

from __future__ import annotations

import json
import queue
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROTOCOL = ROOT / "protocol"

_boxes: dict[str, queue.Queue] = {}
_lock = threading.Lock()
_run_dir: Path | None = None


def _box(name: str) -> queue.Queue:
    with _lock:
        if name not in _boxes:
            _boxes[name] = queue.Queue()
        return _boxes[name]


def begin_run() -> Path:
    """Start a new run directory. Returns its path."""
    global _run_dir
    PROTOCOL.mkdir(parents=True, exist_ok=True)
    n = 1
    while (PROTOCOL / f"run_{n:03d}").exists():
        n += 1
    run = PROTOCOL / f"run_{n:03d}"
    run.mkdir()
    with _lock:
        _boxes.clear()
        _run_dir = run
    return run


def send(to: str, msg: dict) -> None:
    payload = dict(msg)
    payload["actor"] = to
    kind = str(payload.get("type") or "other")
    try:
        if _run_dir is not None and kind != "stop":
            path = _run_dir / f"{kind}.jsonl"
            with path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(payload) + "\n")
    except OSError:
        pass
    _box(to).put(payload)


def recv(who: str, timeout: float | None = 30) -> dict:
    return _box(who).get(timeout=timeout)


def reset() -> Path:
    return begin_run()
