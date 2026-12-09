from order_deduplication import OrderUpdate, decide_duplicate


def test_repeated_fulfillment_update_is_rejected() -> None:
    old = OrderUpdate("ord-1042", "fulfillment", "Leave at front desk", "packed", "rcpt-8")
    new = OrderUpdate("ord-1042", "customer_order_update", "Please leave at front desk", "packed", "rcpt-8")

    vectors = {
        old.as_text(): [1.0, 0.0, 0.0],
        new.as_text(): [0.99, 0.05, 0.0],
    }
    decision = decide_duplicate(new, old, vectors.__getitem__)

    assert decision.duplicate is True
    assert decision.reason == "same order update is semantically repeated"


def test_checkout_for_a_different_order_is_accepted() -> None:
    old = OrderUpdate("ord-1042", "receipt", "Paid online", "complete")
    new = OrderUpdate("ord-1043", "checkout", "Paid online", "complete")

    decision = decide_duplicate(new, old, lambda _: [1.0, 0.0])

    assert decision.duplicate is False
    assert decision.reason == "different order"

