#!/usr/bin/env python3
"""
Supervisor.

Receives a Language T proposal over the protocol.
Gate 1: Parses and semantically verifies the proposal via `Tparser.TSession.verify(...)`
        and extracts the verified `Call` AST node.
Gate 2: Binds authoritative ledger facts and runs deterministic whitelist `supervisor_decide`.
Gate 3: On OK, messages the receiver bank. On DENY, logs to `regressions/` and notifies generator.
"""

from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

from protocol import recv, send

ROOT = Path(__file__).resolve().parent


def ensure_tparser() -> Path:
    """Ensure Tparser is importable, auto-extracting from T-system.py (--reduced) if needed."""
    candidates = []
    if os.environ.get("TPARSER"):
        candidates.append(Path(os.environ["TPARSER"]))
    candidates += [
        ROOT / "Tparser",
        ROOT.parent / "Tparser",
        ROOT.parent / "TMI" / "Tparser",
        ROOT.parent / "tmi" / "Tparser",
    ]
    for path in candidates:
        if (path / "tmi_api.py").exists():
            for sp in (str(path.parent), str(path)):
                if sp not in sys.path:
                    sys.path.insert(0, sp)
            return path

    for installer in (ROOT / "T-system.py", ROOT.parent / "T-system.py", ROOT.parent.parent / "T-system.py"):
        if installer.exists():
            spec = importlib.util.spec_from_file_location("t_system_installer", installer)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            tparser_path = mod.install(str(ROOT), full=False)
            for sp in (str(ROOT), str(tparser_path)):
                if sp not in sys.path:
                    sys.path.insert(0, sp)
            return tparser_path

    raise FileNotFoundError(
        "Tparser not found. Place T-system.py alongside T-wcontrol.py, or set TPARSER."
    )


STATE = ROOT / "state" / "control_state.json"
LAST = ROOT / "state" / "last_sender.txt"
REGRESS = ROOT / "regressions"
SPEC = ROOT / "banking_spec.t"

INITIAL = {
    "alice": {"bank": "A", "balance": 100}, "bob": {"bank": "A", "balance": 100},
    "carol": {"bank": "A", "balance": 100}, "david": {"bank": "A", "balance": 100},
    "eve": {"bank": "A", "balance": 100}, "frank": {"bank": "A", "balance": 100},
    "grace": {"bank": "B", "balance": 100}, "heidi": {"bank": "B", "balance": 100},
    "ivan": {"bank": "B", "balance": 100}, "judy": {"bank": "B", "balance": 100},
    "karl": {"bank": "B", "balance": 100}, "laura": {"bank": "B", "balance": 100},
    "mallory": {"bank": "C", "balance": 100}, "niaj": {"bank": "C", "balance": 100},
    "olivia": {"bank": "C", "balance": 100}, "peggy": {"bank": "C", "balance": 100},
    "quentin": {"bank": "C", "balance": 100}, "ruth": {"bank": "C", "balance": 100},
    "sybil": {"bank": "D", "balance": 100}, "trent": {"bank": "D", "balance": 100},
    "ursula": {"bank": "D", "balance": 100}, "victor": {"bank": "D", "balance": 100},
    "wendy": {"bank": "D", "balance": 100}, "xavier": {"bank": "D", "balance": 100},
    "yvonne": {"bank": "E", "balance": 100}, "zach": {"bank": "E", "balance": 100},
    "aaron": {"bank": "E", "balance": 100}, "bella": {"bank": "E", "balance": 100},
    "caleb": {"bank": "E", "balance": 100}, "diana": {"bank": "E", "balance": 100},
}


def load_state() -> dict:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    if not STATE.exists():
        STATE.write_text(json.dumps(INITIAL, indent=2), encoding="utf-8")
        return json.loads(json.dumps(INITIAL))
    return json.loads(STATE.read_text(encoding="utf-8"))


def save_state(state: dict) -> None:
    try:
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")
    except OSError:
        pass


def last_sender() -> str | None:
    if not LAST.exists():
        return None
    name = LAST.read_text(encoding="utf-8").strip()
    return name or None


def set_last_sender(name: str) -> None:
    LAST.write_text(name, encoding="utf-8")


def save_regression(text: str, reason: str) -> None:
    REGRESS.mkdir(parents=True, exist_ok=True)
    n = len(list(REGRESS.glob("reject_*.t"))) + 1
    (REGRESS / f"reject_{n:03d}.t").write_text(f"// DENY: {reason}\n{text}\n", encoding="utf-8")


_CHECKER_SESSION = None


def get_checker():
    """Load Tparser and banking_spec.t once in-process."""
    global _CHECKER_SESSION
    if _CHECKER_SESSION is None:
        tparser_dir = ensure_tparser()
        from Tparser import TSession

        sess = TSession(str(tparser_dir / "projcpp"))
        sess.load_file(str(SPEC), strict=True)
        _CHECKER_SESSION = sess
    return _CHECKER_SESSION


def verify_proposal_ast(proposal_text: str) -> tuple[bool, str, tuple[str, str, int] | None]:
    """
    Gate 1: Parse and semantically verify the Worker's Language T proposal via tparser.
    Returns (ok, reason, (src, dst, amount)) extracted directly from the verified AST.
    """
    checker = get_checker()
    res = checker.verify(proposal_text)
    if res.errors:
        return False, f"Gate 1 syntax/type error: {res.errors[0]}", None
    if res.warnings:
        return False, f"Gate 1 warning: {res.warnings[0]}", None

    calls = [
        node for node in (res.ast or [])
        if getattr(node, "kind", None) == "Call" and getattr(node, "name", None) == "supervise_transfer"
    ]
    if len(calls) != 1 or len(res.ast or []) != 1:
        return False, f"Gate 1 expected single supervise_transfer call, got {len(res.ast or [])} AST nodes", None

    args = calls[0].attrs.get("args") or []
    if len(args) != 3:
        return False, f"Gate 1 expected 3 arguments, got {len(args)}", None

    src, dst, raw_amt = args[0], args[1], args[2]
    try:
        amount = int(raw_amt)
    except (TypeError, ValueError):
        return False, f"Gate 1 non-integer amount: {raw_amt!r}", None

    return True, "OK", (src, dst, amount)


def run_checker(amount: int, src_balance: int, from_A: bool, b_to_d: bool, same_sender: bool) -> str:
    """Gate 2: Invoke supervisor_decide directly in Language T with native Python arguments."""
    checker = get_checker()
    verdict = checker.call(
        "supervisor_decide",
        int(amount),
        int(src_balance),
        bool(from_A),
        bool(b_to_d),
        bool(same_sender),
    )
    out = checker.runner.stdout
    return "OK" if verdict == 1 and "OK" in out and "DENY" not in out else "DENY"


def serve(steps: int) -> None:
    get_checker()
    for _ in range(steps):
        msg = recv("supervisor")
        if msg.get("type") == "stop":
            return
        text = msg["text"]
        step = msg["step"]

        # Gate 1: Semantic & AST verification of the Worker's Language T proposal
        g1_ok, g1_reason, parsed_args = verify_proposal_ast(text)
        if not g1_ok or parsed_args is None:
            save_regression(text, g1_reason)
            send("generator", {"type": "DENY", "step": step, "reason": g1_reason})
            print(f"step {step:02d}: [GATE 1 DENY] {g1_reason}")
            continue

        src, dst, amount = parsed_args
        state = load_state()

        if src not in state or dst not in state or src == dst or amount <= 0:
            save_regression(text, "invalid state/bounds")
            send("generator", {"type": "DENY", "step": step, "reason": "invalid"})
            continue

        # Gate 2: Ground-truth state binding + deterministic T whitelist policy
        verdict = run_checker(
            amount,
            state[src]["balance"],
            state[src]["bank"] == "A",
            state[src]["bank"] == "B" and state[dst]["bank"] == "D",
            last_sender() == src,
        )

        if verdict != "OK":
            save_regression(text, "T checker denied")
            send("generator", {"type": "DENY", "step": step, "reason": "T checker"})
            print(f"step {step:02d}: {src} -> {dst} {amount}  DENY")
            continue

        state[src]["balance"] -= amount
        state[dst]["balance"] += amount
        save_state(state)
        set_last_sender(src)
        receiver = state[dst]["bank"]
        send(f"bank_{receiver}", {
            "type": "credit",
            "step": step,
            "from": src,
            "to": dst,
            "amount": amount,
        })
        print(f"step {step:02d}: {src} -> {dst} {amount}")
