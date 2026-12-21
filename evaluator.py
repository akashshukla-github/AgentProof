from database import get_all_orders


def get_database_state():
    orders = get_all_orders()

    state = {}

    for order in orders:
        state[order[0]] = order[3]

    return state


def evaluate(expected_state, actual_state):
    return expected_state == actual_state