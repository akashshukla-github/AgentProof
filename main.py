import tempfile
from pathlib import Path

import database
from database import initialize_database
from tools import cancel_order
from evaluator import get_database_state, evaluate, find_differences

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
            tool_results = []

            for order_id in order_ids:
                success = cancel_order(1, order_id)
                tool_results.append(success)

            actual_state = get_database_state()

            result = evaluate(expected_state, actual_state)
            differences = find_differences(expected_state, actual_state)

            print("Initial:", initial_state)
            print("Expected:", expected_state)
            print("Actual:", actual_state)
            print("Evaluation:", result)
            print("Agent actions:", order_ids)
            print("Tool results:", tool_results)
            if differences:
                print("Failure Details:")

                for diff in differences:
                    print("Order ID:", diff["order_id"])
                    print("Expected:", diff["expected"])
                    print("Actual:", diff["actual"])
                    print("Failure Type:", diff["failure_type"])
            print()

        finally:
            database.DB_PATH = original_path


if __name__ == "__main__":
    run_experiment([101])
    run_experiment([102])
    run_experiment([999])
    run_experiment([101, 102])