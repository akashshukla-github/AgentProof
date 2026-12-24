from database import get_all_orders


def get_database_state():
    orders = get_all_orders()

    state = {}

    for order in orders:
        state[order[0]] = order[3]

    return state


def evaluate(expected_state, actual_state):
    return expected_state == actual_state

def classify_failure(expected, actual):

    if expected is None:
        return "UNEXPECTED_ORDER"

    elif actual is None:
        return "MISSING_ORDER"

    elif expected == "Cancelled" and actual == "Active":
        return "MISSED_CANCELLATION"

    elif expected == "Active" and actual == "Cancelled":
        return "UNINTENDED_CANCELLATION"

    else:
        return "INCORRECT_STATUS"


def find_differences(expected_state, actual_state):

    differences = []

    all_order_ids = expected_state.keys() | actual_state.keys()

    for order_id in sorted(all_order_ids):

        expected_status = expected_state.get(order_id)
        actual_status = actual_state.get(order_id)

        if expected_status != actual_status:

            differences.append({
                "order_id": order_id,
                "expected": expected_status,
                "actual": actual_status,
                "failure_type": classify_failure(
                    expected_status,
                    actual_status
                )
            })

    return differences


def evaluate_process(trace):

    successful_actions = set()
    issues = []

    for event in trace:

        action = (
            event["tool"],
            event["customer_id"],
            event["order_id"]
        )

        if action in successful_actions:

            issues.append({
                "step": event["step"],
                "failure_type": "REDUNDANT_ACTION",
                "order_id": event["order_id"]
            })

        if event["success"]:
            successful_actions.add(action)

    return issues