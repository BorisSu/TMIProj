#!/usr/bin/env python3
"""Bank-client script. Runs only on the OK path. Asserts the credit occurred."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANKS = Path(__file__).resolve().parent
STATE = ROOT / "state" / "balances.json"


def apply_notice(bank: str) -> None:
    notice = BANKS / f"notice_{bank}.json"
    if not notice.exists():
        return
    data = json.loads(notice.read_text(encoding="utf-8"))
    notice.unlink()

    state = json.loads(STATE.read_text(encoding="utf-8"))
    sender_bank = state[data["from"]]["bank"]
    debit_note = BANKS / f"debit_{sender_bank}.json"
    debit_note.write_text(json.dumps(data), encoding="utf-8")

    print(
        f"ASSERT bank {bank}: transfer occurred {data['from']} -> {data['to']} "
        f"amount {data['amount']}; messaged bank {sender_bank} to debit"
    )


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python bank_client.py <A|B|C|D|E>", file=sys.stderr)
        sys.exit(2)
    apply_notice(sys.argv[1].upper())


if __name__ == "__main__":
    main()
