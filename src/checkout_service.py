"""Small application-shaped entry point for an order update intake."""

from dataclasses import asdict
import json
import sys

from order_deduplication import OrderUpdate, decide_duplicate, infrai_embed


def inspect_update(payload: dict[str, object]) -> dict[str, object]:
    incoming = OrderUpdate(
        order_id=str(payload["order_id"]),
        event_type=str(payload["event_type"]),
        customer_note=str(payload["customer_note"]),
        fulfillment_status=str(payload["fulfillment_status"]),
        receipt_number=(str(payload["receipt_number"]) if payload.get("receipt_number") else None),
    )
    previous_payload = payload.get("previous")
    if not isinstance(previous_payload, dict):
        raise ValueError("previous order update is required")
    previous = OrderUpdate(
        order_id=str(previous_payload["order_id"]),
        event_type=str(previous_payload["event_type"]),
        customer_note=str(previous_payload["customer_note"]),
        fulfillment_status=str(previous_payload["fulfillment_status"]),
        receipt_number=(
            str(previous_payload["receipt_number"])
            if previous_payload.get("receipt_number")
            else None
        ),
    )
    decision = decide_duplicate(incoming, previous, infrai_embed)
    return {"decision": asdict(decision), "accepted": not decision.duplicate}


if __name__ == "__main__":
    print(json.dumps(inspect_update(json.load(sys.stdin)), indent=2))

