"""Exercise the real SQLite shop, tool and evaluator together."""
import pytest

import database
import main
from evaluator import evaluate, get_database_state
from tools import cancel_order


@pytest.fixture
def shop(tmp_path, monkeypatch):
    # Give every test its own shop, even if a previous test failed.
    path = tmp_path / "shop.db"
    monkeypatch.setattr(database, "DB_PATH", str(path))
    database.initialize_database()
    return path


def test_cancel_only_requested_item(shop):
    assert get_database_state() == {101: "Active", 102: "Active", 103: "Active", 104: "Delivered"}
    assert cancel_order(1, 101) is True
    expected = {101: "Cancelled", 102: "Active", 103: "Active", 104: "Delivered"}
    assert evaluate(expected, get_database_state()) is True


@pytest.mark.parametrize("customer, order", [(1, 103), (2, 104), (1, 999)],
                         ids=["wrong-owner", "delivered", "missing"])
def test_rejected_request_changes_nothing(shop, customer, order):
    before = get_database_state()
    assert cancel_order(customer, order) is False
    assert get_database_state() == before


@pytest.mark.parametrize(
    "orders, results, outcome, process",
    [
        ([101], [True], True, True),
        ([102], [True], False, True),
        ([999], [False], False, True),
        ([101, 102], [True, True], False, True),
        ([101, 101], [True, False], True, False),
    ],
    ids=["correct", "wrong-item", "unknown", "extra", "duplicate"],
)
def test_experiment(shop, capsys, orders, results, outcome, process):
    before = shop.read_bytes()
    trace = main.run_experiment(orders)
    lines = capsys.readouterr().out.splitlines()
    assert f"Outcome Evaluation: {outcome}" in lines
    assert f"Process Evaluation: {process}" in lines
    assert trace == [
        {"step": i, "tool": "cancel_order", "customer_id": 1, "order_id": order, "success": ok}
        for i, (order, ok) in enumerate(zip(orders, results), start=1)
    ]
    assert database.DB_PATH == str(shop)
    assert shop.read_bytes() == before


def test_restore_path_after_error(shop, monkeypatch):
    def offline(customer_id, order_id):
        raise RuntimeError("tool offline")

    monkeypatch.setattr(main, "cancel_order", offline)
    with pytest.raises(RuntimeError, match="tool offline"):
        main.run_experiment([101])
    assert database.DB_PATH == str(shop)
    assert get_database_state()[101] == "Active"
