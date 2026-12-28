# Banking control probe

Specification in T. Decision by the Tparser runner.
Banks are emulators outside the system. They speak a protocol.

## Loop

generator -> numbers -> worker -> proposal -> supervisor
supervisor starts the runner; the runner prints OK or DENY
OK   -> receiver bank credits -> sender bank debits -> completed -> generator
DENY -> generator

## Run

    python T-wcontrol.py
    python run_system.py
    python run_system.py 50

Console: blank status on OK, DENY on reject.
Full message trace: protocol/log.jsonl
