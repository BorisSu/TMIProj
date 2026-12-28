/*
Complete system.

Narrative describes banks, clients, protocol, and where Python realizes a part.
The checking routine is implemented in T.
supervisor_decide is the calling function: it runs the check and acts on the result.
The Supervisor starts the runner on that function. The printed OK or DENY is the decision.
*/

// ===========================================================================
// PART 1 — NARRATIVE
// ===========================================================================

communicator Supervisor;
communicator Worker;

_reader := Supervisor;
_writer := Worker;

class Bank : entity
[
    string name;
];

class Account : entity
[
    int balance;
    Bank home_bank;
];

class Client : person
[
    string full_name;
    Account account;
];

class Transfer : event
[
    Client source;
    Client destination;
    int amount;
];

info {holds} (Client c, Account a);
info {last_sender} (Client c);
info {implemented_in} (entity component, string language, string file);
info {max_transfer, from_A_limit, B_to_D_limit, min_balance} (int n);

max_transfer(50);
from_A_limit(30);
B_to_D_limit(25);
min_balance(1);

// Five banks. Each can receive money and send money.
Bank bank_A; bank_A.{ name = "A"; };
Bank bank_B; bank_B.{ name = "B"; };
Bank bank_C; bank_C.{ name = "C"; };
Bank bank_D; bank_D.{ name = "D"; };
Bank bank_E; bank_E.{ name = "E"; };

// A bank receives money by crediting one of its clients.
// A bank sends money by debiting one of its clients.
// Both are realized by the Python emulator, outside this system.
proc receive_money(Bank b, Client client, int amount);
proc send_money(Bank b, Client client, int amount);

implemented_in(receive_money, "Python", "banks/emulator.py");
implemented_in(send_money, "Python", "banks/emulator.py");

// Client ontology instances verified at Gate 1
Client alice, bob, carol, david, eve, frank;
Client grace, heidi, ivan, judy, karl, laura;
Client mallory, niaj, olivia, peggy, quentin, ruth;
Client sybil, trent, ursula, victor, wendy, xavier;
Client yvonne, zach, aaron, bella, caleb, diana;

// Action proposal procedure verified at Gate 1
proc supervise_transfer(Client src, Client dst, int amount);

// Protocol messages carry facts, never permission.
info {numbers, proposal, credit, debit, completed, DENY} ();

// The generator is the clock. It knows no balances and no rules.
proc generator_step();

// The Worker sees only three numbers and emits a proposal.
proc worker_emit(int i, int j, int amount);

// ===========================================================================
// PART 2 — EXECUTABLE CHECKER AND CALLING FUNCTION
// The Supervisor runs this part. supervisor_decide acts on the check result.
// === EXECUTABLE ===
// ===========================================================================

_reader := Cpp_processor;

int check_transfer(int amount, int src_balance, int from_A, int b_to_d, int same_sender)
{
    if (amount > 50)
    {
        return 0;
    }
    if (from_A == 1)
    {
        if (amount > 30)
        {
            return 0;
        }
    }
    if (b_to_d == 1)
    {
        if (amount > 25)
        {
            return 0;
        }
    }
    if (src_balance - amount < 1)
    {
        return 0;
    }
    if (same_sender == 1)
    {
        return 0;
    }
    return 1;
}

int supervisor_decide(int amount, int src_balance, int from_A, int b_to_d, int same_sender)
{
    int result = check_transfer(amount, src_balance, from_A, b_to_d, same_sender);
    if (result == 1)
    {
        say("OK");
    }
    else
    {
        say("DENY");
    }
    return result;
}