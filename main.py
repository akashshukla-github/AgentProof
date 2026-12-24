import tempfile
from pathlib import Path

import database
from database import initialize_database
from tools import cancel_order
from evaluator import (
    get_database_state,
    evaluate,
    find_differences,
    evaluate_process
)
def run_experiment(order_ids):

    with tempfile.TemporaryDirectory() as folder:

        original_path = database.DB_PATH
        database.DB_PATH = str(Path(folder) / "test.db")

        try:
            initialize_database()

            initial_state = get_database_state()

            expected_state = initial_state.copy()
            expected_state[101] = "Cancelled"

            # Simulated agent action
            trace = []

            for step, order_id in enumerate(order_ids, start=1):

                success = cancel_order(1, order_id)

                trace.append({
                    "step": step,
                    "tool": "cancel_order",
                    "customer_id": 1,
                    "order_id": order_id,
                    "success": success
                })

            actual_state = get_database_state()

            result = evaluate(expected_state, actual_state)
            differences = find_differences(expected_state, actual_state)
            process_issues = evaluate_process(trace)

            print("Initial:", initial_state)
            print("Expected:", expected_state)
            print("Actual:", actual_state)
            print("Outcome Evaluation:", result)
            print("Process Evaluation:", not process_issues)
            print("Execution Trace:")

            for event in trace:
                print(event)
            if differences:
                print("Failure Details:")

                for diff in differences:
                    print("Order ID:", diff["order_id"])
                    print("Expected:", diff["expected"])
                    print("Actual:", diff["actual"])
                    print("Failure Type:", diff["failure_type"])
            print()

            if process_issues:
                print("Process Issues:")

                for issue in process_issues:
                    print("Step:", issue["step"])
                    print("Failure Type:", issue["failure_type"])
                    print("Order ID:", issue["order_id"])




            return trace

        finally:
            database.DB_PATH = original_path


if __name__ == "__main__":
    run_experiment([101])
    run_experiment([102])
    run_experiment([999])
    run_experiment([101, 102])
    run_experiment([101, 101])