"""Unit tests for the final state and the sequence of actions."""
import pytest

from evaluator import classify_failure, evaluate, evaluate_process, find_differences


def test_correct_state():
    expected = {101: "Cancelled", 102: "Active"}
    actual = {101: "Cancelled", 102: "Active"}
    assert evaluate(expected, actual) is True
    assert find_differences(expected, actual) == []


def test_incorrect_state():
    assert evaluate({101: "Cancelled"}, {101: "Active"}) is False


def test_unintended_cancellation():
    expected = {101: "Cancelled", 102: "Active"}
    actual = {101: "Cancelled", 102: "Cancelled"}
    assert evaluate(expected, actual) is False


@pytest.mark.parametrize(
    "expected, actual, failure_type",
    [
        ("Cancelled", "Active", "MISSED_CANCELLATION"),
        ("Active", "Cancelled", "UNINTENDED_CANCELLATION"),
        ("Active", None, "MISSING_ORDER"),
        (None, "Active", "UNEXPECTED_ORDER"),
        ("Delivered", "Active", "INCORRECT_STATUS"),
    ],
)
def test_classify_failure(expected, actual, failure_type):
    assert classify_failure(expected, actual) == failure_type


def test_find_differences():
    expected = {101: "Cancelled", 102: "Active"}
    actual = {101: "Active", 102: "Cancelled"}
    assert find_differences(expected, actual) == [
        {"order_id": 101, "expected": "Cancelled", "actual": "Active",
         "failure_type": "MISSED_CANCELLATION"},
        {"order_id": 102, "expected": "Active", "actual": "Cancelled",
         "failure_type": "UNINTENDED_CANCELLATION"},
    ]


def test_missing_and_unexpected_orders():
    differences = find_differences({101: "Active"}, {105: "Active"})
    assert [(d["order_id"], d["failure_type"]) for d in differences] == [
        (101, "MISSING_ORDER"), (105, "UNEXPECTED_ORDER")
    ]


def test_redundant_action():
    trace = [
        {"step": 1, "tool": "cancel_order", "customer_id": 1, "order_id": 101, "success": True},
        {"step": 2, "tool": "cancel_order", "customer_id": 1, "order_id": 101, "success": False},
    ]
    assert evaluate_process(trace) == [
        {"step": 2, "failure_type": "REDUNDANT_ACTION", "order_id": 101}
    ]


def test_valid_retry():
    trace = [
        {"step": 1, "tool": "cancel_order", "customer_id": 1, "order_id": 101, "success": False},
        {"step": 2, "tool": "cancel_order", "customer_id": 1, "order_id": 101, "success": True},
    ]
    assert evaluate_process(trace) == []
