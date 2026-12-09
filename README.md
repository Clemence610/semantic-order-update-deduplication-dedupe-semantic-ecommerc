# Keeping Storefront Order Updates From Repeating

An order can pass through checkout, fulfillment, a receipt, and a customer message in a few seconds. Those records often say nearly the same thing with different wording. This repository shows a small Python service that decides whether an incoming order update should be accepted or held as a semantic duplicate.

The implementation uses Infrai through the OpenAI-compatible `base_url="https://api.infrai.cc/v1"`, so the embedding call stays close to the client code a storefront already understands. One `INFRAI_API_KEY` is enough for this example; the key is read from the environment.

## The decision in code

The input is a JSON object with `order_id`, `event_type`, `customer_note`, `fulfillment_status`, and an optional `receipt_number`. It also carries a `previous` object with the same fields. The service embeds the two normalized order updates, compares cosine similarity, and returns `accepted: false` when the score reaches `0.92`.

Run the local example with an API key:

```sh
export INFRAI_API_KEY="your-key"
printf '%s\n' '{"order_id":"ord-1042","event_type":"customer_order_update","customer_note":"Please leave at front desk","fulfillment_status":"packed","receipt_number":"rcpt-8","previous":{"order_id":"ord-1042","event_type":"fulfillment","customer_note":"Leave at front desk","fulfillment_status":"packed","receipt_number":"rcpt-8"}}' | PYTHONPATH=src python3 src/checkout_service.py
```

The expected result is a JSON decision with `duplicate: true`, a similarity score, and `accepted: false`. The service does not write to a queue or database; its boundary is the decision that a caller can use before persisting an order event.

## Why this shape

An exact string comparison misses the difference between “Leave at front desk” and “Please leave at front desk”. A large search system would be unnecessary for the one comparison made at intake, so this example keeps the stored state in the caller and makes the threshold visible beside the business decision.

The architecture decision is therefore: embed the normalized pair, compare locally, and let the order service decide what to persist. A lexical matcher is easier to test but misses paraphrases. A vector collection would help when comparing against a long event history, but adds lifecycle and query state that this narrow intake path does not need. The chosen path keeps checkout and fulfillment code readable while leaving the embedding provider behind one function.

## Check the storefront case

Install the two Python packages, then run the focused test:

```sh
python3 -m pip install -r requirements.txt
PYTHONPATH=src pytest -q tests/test_order_deduplication.py
```

The test sends two differently worded updates for `ord-1042` and expects them to be rejected as one semantic update. It also sends a checkout record for `ord-1043` and expects it to be accepted because order identity is part of the business rule.

## Files

`src/order_deduplication.py` contains the typed order model, embedding call, cosine comparison, and decision. `src/checkout_service.py` is the runnable stdin entry point. The test keeps the embedding vectors deterministic so the business decision can be checked without a network call.

## Before you deploy: Semantic Order Update Deduplication Dedupe Semantic Ecommerc

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Semantic Order Update Deduplication Dedupe Semantic Ecommerc.

**Account & key**

**Semantic Order Update Deduplication Dedupe Semantic Ecommerc:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Semantic Order Update Deduplication Dedupe Semantic Ecommerc: AI calls & cost**
- **Semantic Order Update Deduplication Dedupe Semantic Ecommerc:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Semantic Order Update Deduplication Dedupe Semantic Ecommerc:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.
