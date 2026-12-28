/*
Original (Gap-Closed Natural English):
The system manages money transfers among thirty clients across five banks named A, B, C, D, and E. Each client holds a single account at one home bank, and each account tracks an integer balance.
Four participants interact: a Generator, a Worker, a Supervisor, and an external Python emulator (banks/emulator.py).
The Generator acts solely as the system clock: on each tick, it steps forward without knowing any account balances or transfer rules.
When the Generator steps, the Worker sees only three numbers—a sender index, a receiver index, and a transfer amount—and emits a transfer proposal.
Protocol messages exchanged in the system carry only facts (such as numbers, proposals, credits, debits, completions, or denials) and never grant permission on their own.
Upon receiving a proposal, the Supervisor checks the transfer against five rules:
1. No transfer may exceed 50.
2. Transfers originating from Bank A may not exceed 30.
3. Transfers from Bank B to Bank D may not exceed 25.
4. A transfer may not leave the sender's account balance below 1.
5. The same sender may not send twice in a row.
If all five rules pass, the Supervisor approves the transfer and prints "OK"; otherwise, it rejects the transfer and prints "DENY".
Actual account changes happen outside the Language T core in the Python emulator (banks/emulator.py), where a bank receives money by crediting its client's account and sends money by debiting its client's account.
*/

// ===========================================================================
// ===========================================================================
// PART 1 — FULLY DECOMPOSED ATOMIC ONTOLOGY & RULES
// ===========================================================================

communicator Supervisor;
communicator Worker;
communicator Generator;
communicator PythonEmulator;

_reader := Supervisor;
_writer := Worker;

// Core atomic classes
class System : entity;
class Clock : entity;
class Rule : entity;
class Fact : entity;
class Permission : entity;
class Number : quantity;
class Message : entity;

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

// Pure atomic predicates & actions
info {is} (entity item, entity category);
info {knows} (communicator agent, entity target);
info {only} (entity target);
info {count} (entity.. items, int n);
info {from, to} (Transfer t, Bank b);
info {exceeds, less_than} (int a, int b);
info {outside} (entity component, System sys);
info {implemented_in} (entity component, string language, string file);
info {holds} (Client c, Account a);
info {last_sender} (Client c);
info {numbers, proposal, credit, debit, completed, OK, DENY} ();

proc see(communicator agent, entity target);
proc carry(Message msg, entity payload);
proc credit_account(Account acc, int amount);
proc debit_account(Account acc, int amount);
proc receive_money(Bank b, Client client, int amount);
proc send_money(Bank b, Client client, int amount);
proc generator_step();
proc worker_emit(int i, int j, int amount);
proc supervise_transfer(Client src, Client dst, int amount);

// System & bank instances
System core_system;
Clock system_clock;
Rule transfer_rules;
Fact protocol_facts;
Permission transfer_permission;
Message protocol_msg;

Bank bank_A; bank_A.{ name = "A"; };
Bank bank_B; bank_B.{ name = "B"; };
Bank bank_C; bank_C.{ name = "C"; };
Bank bank_D; bank_D.{ name = "D"; };
Bank bank_E; bank_E.{ name = "E"; };

Client alice, bob, carol, david, eve, frank;
Client grace, heidi, ivan, judy, karl, laura;
Client mallory, niaj, olivia, peggy, quentin, ruth;
Client sybil, trent, ursula, victor, wendy, xavier;
Client yvonne, zach, aaron, bella, caleb, diana;

// 1. General transfer limit (amount <= 50)
false(exceeds(Transfer.amount, 50));

// 2. Bank A outgoing limit (amount <= 30)
Transfer t_from_A;
from(t_from_A, bank_A);
false(exceeds(t_from_A.amount, 30));

// 3. Bank B to Bank D limit (amount <= 25)
Transfer t_B_to_D;
from(t_B_to_D, bank_B);
to(t_B_to_D, bank_D);
false(exceeds(t_B_to_D.amount, 25));

// 4. Minimum remaining balance (balance >= 1)
false(less_than(Account.balance, 1));

// 5. Repeat sender prohibition (source cannot be last_sender)
false(last_sender(Transfer.source));

// Generator: acts as a clock; knows neither balances nor rules
is(Generator, system_clock);
false(knows(Generator, Account.balance));
false(knows(Generator, transfer_rules));

// Worker: sees only three numbers
Number.. worker_inputs;
count(worker_inputs, 3);
only(worker_inputs);
see(Worker, worker_inputs);

// Protocol messages: carry facts, never permission
carry(protocol_msg, protocol_facts);
false(carry(protocol_msg, transfer_permission));

// External Python realization
receive_money(Bank b, Client client, int amount) => credit_account(client.account, amount);
send_money(Bank b, Client client, int amount) => debit_account(client.account, amount);

implemented_in(receive_money, "Python", "banks/emulator.py");
implemented_in(send_money, "Python", "banks/emulator.py");
outside(receive_money, core_system);
outside(send_money, core_system);

// Pipeline triggers
generator_step() => worker_emit();
worker_emit() => supervise_transfer();

// ===========================================================================
// PART 2 — EXECUTABLE CHECKER AND CALLING FUNCTION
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