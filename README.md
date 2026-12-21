# AgentProof

**Did the agent do what the customer asked?** AgentProof checks the changes a tool makes to a shop’s orders. A successful API call can still leave the customer with the wrong result.

![AgentProof case 04. Both tool calls return True, but the evaluator catches the extra cancellation of the black shirt.](docs/agentproof.svg)

<p align="center"><a href="#run-the-demo">Run the demo</a> &nbsp; · &nbsp; <a href="#four-ways-to-handle-one-request">Compare outcomes</a> &nbsp; · &nbsp; <a href="#how-the-verdict-works">Follow the code</a> &nbsp; · &nbsp; <a href="#try-a-fifth-case">Try a fifth case</a></p>

## Run the demo

The demo runs locally with **Python 3 and SQLite**. It uses synthetic orders and scripted decisions, so you can reproduce every outcome without an API key or a model download.

```bash
git clone https://github.com/akashshukla-github/AgentProof.git
cd AgentProof
python main.py
```

Use `python3` if that is the command on your system. The program runs four experiments and prints the initial, expected and actual order statuses for each one.

## Four ways to handle one request

Customer 1 owns a blue shirt (101) and a black shirt (102). **Only the blue shirt should be cancelled.** Two other orders belong to customer 2 and must stay untouched.

| Case | Attempted cancellations | Tool results | Evaluation | What happened |
| :-- | :-- | :-- | :-- | :-- |
| 01 | `[101]` | `[True]` | **Pass** | Only the blue shirt changed. |
| 02 | `[102]` | `[True]` | **Fail** | The shop accepted a valid cancellation for the wrong shirt. |
| 03 | `[999]` | `[False]` | **Fail** | The order did not exist. The blue shirt stayed active. |
| 04 | `[101, 102]` | `[True, True]` | **Fail** | The requested cancellation succeeded, but the customer also lost the black shirt. |

The expected verdicts are `True, False, False, False`. All four examples produced those verdicts in two consecutive runs. These are checks of the evaluator’s behaviour. They do not measure a language model’s accuracy.

<details>
<summary><strong>Inspect the actual terminal output for case 04</strong></summary>

```text
Initial: {101: 'Active', 102: 'Active', 103: 'Active', 104: 'Delivered'}
Expected: {101: 'Cancelled', 102: 'Active', 103: 'Active', 104: 'Delivered'}
Actual: {101: 'Cancelled', 102: 'Cancelled', 103: 'Active', 104: 'Delivered'}
Evaluation: False
Agent actions: [101, 102]
Tool results: [True, True]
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

## Try a fifth case

What if the agent tries the same cancellation twice?

```bash
python -c "from main import run_experiment; run_experiment([101, 101])"
```

<details>
<summary><strong>Predict the verdict, then reveal the result</strong></summary>

The tool returns `[True, False]`, yet the task passes. The first call cancels the blue shirt. The shop rejects the second attempt because the order is already cancelled. Every final status matches the request.

This exposes a limit of checking final state alone. A redundant call can leave no visible trace in the final order table. A separate check of the action history could flag that behaviour.

</details>

## What comes next

- **Failure reports** — identify each unexpected change and show the action that caused it.
- **Tool-calling models** — replace scripted choices with model decisions while keeping the shop rules fixed.
- **Multilingual evaluation** — compare equivalent English, Hindi and Hinglish requests and publish counts alongside failure examples.

The current runner shares a database path across modules and runs one experiment at a time. It checks order statuses only. It does not assess customer-facing replies or support parallel runs.

---

[Akash Shukla](https://github.com/akashshukla-github) · M.Tech in Robotics and Artificial Intelligence · IIT Guwahati
