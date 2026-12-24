# AgentProof

[![AgentProof tests](https://github.com/akashshukla-github/AgentProof/actions/workflows/tests.yml/badge.svg)](https://github.com/akashshukla-github/AgentProof/actions/workflows/tests.yml) · [Engineering notes](docs/day-02.md) · [Run the tests](#run-the-tests)

**Did the agent do what the customer asked?** AgentProof checks the changes a tool makes to a shop’s orders. A successful tool call can still leave the customer with the wrong result.

![AgentProof case 04. Both tool calls return True, but the evaluator catches the extra cancellation of the black shirt.](docs/agentproof.svg)

<p align="center"><a href="#run-the-demo">Run the demo</a> &nbsp; · &nbsp; <a href="#five-ways-to-handle-one-request">Compare outcomes</a> &nbsp; · &nbsp; <a href="#how-the-verdict-works">Follow the code</a> &nbsp; · &nbsp; <a href="#the-duplicate-case">The duplicate case</a></p>

## Run the demo

The demo runs locally with **Python 3 and SQLite**. It uses synthetic orders and scripted decisions, so you can reproduce every outcome without an API key or a model download.

```bash
git clone https://github.com/akashshukla-github/AgentProof.git
cd AgentProof
python main.py
```

Use `python3` if that is the command on your system. The program runs five experiments and prints status differences, tool calls and two verdicts for each one.

## Five ways to handle one request

Customer 1 owns a blue shirt (101) and a black shirt (102). **Only the blue shirt should be cancelled.** Two other orders belong to customer 2 and must stay untouched.

| Case | Order IDs | Outcome | Process | What happened |
| :-- | :-- | :-- | :-- | :-- |
| 01 | `[101]` | Pass | Pass | Only the requested shirt was cancelled. |
| 02 | `[102]` | Fail | Pass | The wrong shirt was cancelled. Order 101 stayed active. |
| 03 | `[999]` | Fail | Pass | No such order exists. Nothing changed. |
| 04 | `[101, 102]` | Fail | Pass | Two successful calls cancelled one shirt too many. |
| 05 | `[101, 101]` | Pass | Fail | The second attempt was redundant. |

**Outcome** compares every order status with the customer's goal. **Process** currently checks only for an action repeated after success. A process pass means no such repetition occurred. It does not guarantee that the chosen item was correct.

<details>
<summary><strong>Inspect the actual terminal output for case 04</strong></summary>

```text
Initial: {101: 'Active', 102: 'Active', 103: 'Active', 104: 'Delivered'}
Expected: {101: 'Cancelled', 102: 'Active', 103: 'Active', 104: 'Delivered'}
Actual: {101: 'Cancelled', 102: 'Cancelled', 103: 'Active', 104: 'Delivered'}
Outcome Evaluation: False
Process Evaluation: True
Execution Trace:
{'step': 1, 'tool': 'cancel_order', 'customer_id': 1, 'order_id': 101, 'success': True}
{'step': 2, 'tool': 'cancel_order', 'customer_id': 1, 'order_id': 102, 'success': True}
Failure Details:
Order ID: 102
Expected: Active
Actual: Cancelled
Failure Type: UNINTENDED_CANCELLATION
```

The only difference between the expected and actual rows is order 102. Checking order 101 alone would have missed the error.

</details>

## How the verdict works

```mermaid
flowchart TD
    A["Create a temporary SQLite shop"] --> B["Read all four order statuses"]
    B --> C["Copy the starting state"]
    C --> D["Set only 101 to Cancelled"]
    B --> E["Run the scripted tool calls"]
    E --> F["Read the saved statuses"]
    D --> G{"Do all statuses match?"}
    F --> G
    G -->|Yes| H["Pass"]
    G -->|No| I["Fail"]
```

The expected answer comes from the customer’s request. If the evaluator used the ID chosen by the agent to decide which order *should* change, it would accept the wrong shirt in case 02.

| File | Where to look |
| :-- | :-- |
| [main.py](main.py) | `run_experiment()` creates a fresh database, sets the expected outcome and runs the actions. |
| [database.py](database.py) | `initialize_database()` creates the shop and seeds four orders. |
| [tools.py](tools.py) | `cancel_order()` checks ownership and active status in one SQL update. |
| [evaluator.py](evaluator.py) | `get_database_state()` maps order IDs to statuses. `evaluate()` compares the two dictionaries. |

## The duplicate case

What if the agent tries the same cancellation twice?

```bash
python -c "from main import run_experiment; run_experiment([101, 101])"
```

<details>
<summary><strong>Predict the verdict, then reveal the result</strong></summary>

The tool returns `[True, False]`, yet the task passes. The first call cancels the blue shirt. The shop rejects the second attempt because the order is already cancelled. Every final status matches the request.

This exposes a limit of checking final state alone. A redundant call can leave no visible trace in the final order table. The process check spots the repeat at step 2 and reports `REDUNDANT_ACTION`.

</details>

## Run the tests

With your virtual environment active, install the development dependency and run pytest.

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

- [12 unit cases](tests/test_evaluator.py) cover status matching, all five failure categories, missing rows and the difference between a retry and a duplicate.
- [10 integration cases](tests/test_shop.py) exercise SQLite, ownership rules, all five scenarios and recovery after a tool error.
- [GitHub Actions](.github/workflows/tests.yml) runs the suite on Python 3.11 and 3.12 for pushes and pull requests.

## What comes next

- **Tool-calling models** — replace scripted choices with model decisions while keeping the shop rules fixed.
- **Multilingual evaluation** — compare equivalent English, Hindi and Hinglish requests and publish counts alongside failure examples.

The current runner shares a database path across modules and runs one experiment at a time. Its trace stays in memory. It does not assess customer-facing replies or support parallel runs.

---

[Akash Shukla](https://github.com/akashshukla-github) · M.Tech in Robotics and Artificial Intelligence · IIT Guwahati
