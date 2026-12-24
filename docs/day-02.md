# Day 2 | A correct result can hide a repeated action

**24 December 2026 · AgentProof engineering notebook**

## Start with the two shirts

Customer 1 wants to cancel only the blue shirt (101). Predict the two verdicts before running each row.

| Calls | Outcome | Process | Evidence |
|---|---|---|---|
| 101 | Pass | Pass | Only the blue shirt changed. |
| 102 | Fail | Pass | The blue shirt stayed active. The black shirt was cancelled. |
| 999 | Fail | Pass | No order changed. The trace shows the invalid ID. |
| 101 then 102 | Fail | Pass | Both cancellations succeeded, including one the customer never requested. |
| 101 then 101 | Pass | Fail | The shop rejected the second attempt. The final state was correct. |

The **outcome** check compares every saved status. The **process** check asks only whether an action was repeated after success. A process pass says nothing about ownership, intent or other policies.

```mermaid
flowchart TD
    A["Run the cancellation tool"] --> B["Read order statuses"]
    A --> C["Record each call and result"]
    B --> D["Compare with expected statuses"]
    C --> E["Look for repeats after success"]
    D --> F["Outcome and differences"]
    E --> G["Process and flagged steps"]
```

## Find and explain the error

1. Combine both sets of order IDs with the union operator. This catches rows that exist on only one side.
2. Sort the IDs for predictable reports. Read each side with get(). A missing ID gives None. This works because the shop requires a status for every stored row.
3. For each mismatch, record the ID, expected value, actual value and category. One wrong choice can cause two mismatches. Case 02 shows both a missed and an unintended cancellation.

**Cost correction.** Collecting the IDs takes linear time on average. Sorting k unique IDs takes up to O(k log k) time, so the complete difference report has that time bound and uses O(k) extra space.

## Retry or duplicate?

Each trace entry records the step number, tool, customer, order and success flag. A set remembers the successful combinations of tool, customer and order.

- A failed call followed by a successful call produces no duplicate warning. Test this with a hand-written trace since our shop does not simulate a temporary outage.
- A successful call followed by another attempt on that item flags the second step, even if the second call fails.
- This rule alone cannot decide whether a retry was wise. A permanently invalid request may keep failing. A future agent should use error reasons and a retry limit.

## Read the tests

| Term | What to look for |
|---|---|
| Unit test | Feed dictionaries or traces to one evaluator function. No database setup. |
| Parameterisation | The same test runs once for each row of inputs. Each row gets its own result. |
| Integration test | The cancellation tool writes to a real temporary SQLite database. The evaluator reads it back. |
| Fixture | The shop function prepares a fresh shop for each test that asks for it. |
| tmp_path | Pytest gives each test its own temporary directory. |
| monkeypatch | Temporarily changes the database path or replaces the tool with one that raises an error. Pytest restores the original value. |
| capsys | Reads printed output so tests can check the two verdicts the user sees. |
| Continuous integration | GitHub Actions runs the suite on a clean machine when code changes. |

## Reproduce and revise

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m pytest -v -k "retry or redundant"
```

The suite has 12 unit cases and 10 integration cases. A passing test can mean the evaluator correctly rejected an agent mistake. The tests measure code behaviour. The agent actions are scripted.

**Debugging note.** Zero collected tests means pytest did not discover any tests. Check the folder, filenames and function names before changing the assertions.

**Explain in an interview.** Show cases 04 and 05 side by side. Describe what each check can see and why one number loses information. Then explain why these two tests cannot establish model accuracy.

**Next experiment.** Make a prediction for three attempts on order 101. Which steps should be flagged? Verify with the command below.

```powershell
python -c "from main import run_experiment; run_experiment([101, 101, 101])"
```

Record your prediction, observed steps and one limitation. The next milestone is letting a model choose the tool while Python keeps control of customer identity and order permissions.
