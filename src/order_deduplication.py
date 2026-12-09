"""Semantic duplicate decisions for storefront order events."""

from dataclasses import dataclass
import math
import os
from typing import Callable, Sequence

from openai import OpenAI


@dataclass(frozen=True)
class OrderUpdate:
    order_id: str
    event_type: str
    customer_note: str
    fulfillment_status: str
    receipt_number: str | None = None

    def as_text(self) -> str:
        receipt = self.receipt_number or "none"
        return (
            f"order {self.order_id}; event {self.event_type}; "
            f"note {self.customer_note}; fulfillment {self.fulfillment_status}; "
            f"receipt {receipt}"
        )


@dataclass(frozen=True)
class DeduplicationDecision:
    duplicate: bool
    similarity: float
    reason: str


def cosine_similarity(left: Sequence[float], right: Sequence[float]) -> float:
    if len(left) != len(right) or not left:
        raise ValueError("embeddings must have the same non-zero dimension")
    left_norm = math.sqrt(sum(value * value for value in left))
    right_norm = math.sqrt(sum(value * value for value in right))
    if left_norm == 0 or right_norm == 0:
        raise ValueError("embeddings must not be zero vectors")
    return sum(a * b for a, b in zip(left, right)) / (left_norm * right_norm)


def decide_duplicate(
    incoming: OrderUpdate,
    previous: OrderUpdate,
    embed: Callable[[str], Sequence[float]],
    threshold: float = 0.92,
) -> DeduplicationDecision:
    if incoming.order_id != previous.order_id:
        return DeduplicationDecision(False, 0.0, "different order")
    similarity = cosine_similarity(embed(incoming.as_text()), embed(previous.as_text()))
    duplicate = similarity >= threshold
    reason = "same order update is semantically repeated" if duplicate else "meaningful order change"
    return DeduplicationDecision(duplicate, similarity, reason)


def infrai_embed(text: str) -> Sequence[float]:
    api_key = os.environ["INFRAI_API_KEY"]
    client = OpenAI(api_key=api_key, base_url="https://api.infrai.cc/v1")
    response = client.embeddings.create(model="text-embedding-3-small", input=text)
    return response.data[0].embedding

