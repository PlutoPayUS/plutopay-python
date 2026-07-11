# PlutoPay Python SDK

The official [PlutoPay](https://plutopayus.com) SDK for Python — accept card, ACH, terminal, and hosted-checkout payments.

- 📘 Docs: **https://docs.plutopayus.com**
- 🧩 Typed methods for every endpoint, generated from the [OpenAPI spec](./openapi.yaml)
- 🔁 Automatic retries with backoff on `429` / `5xx`
- 🔐 Webhook signature verification helper
- 💵 All amounts are integers in cents

> **Status:** published to GitHub; the PyPI release (`pip install plutopay`) is coming soon. Until then, install from GitHub.

## Install

```bash
pip install git+https://github.com/PlutoPayUS/plutopay-python.git
```

Requires Python 3.9+.

## Quick start

```python
from plutopay import PlutoPay
from plutopay.models.create_transaction_request import CreateTransactionRequest

pluto = PlutoPay(api_key="sk_live_...")

txn = pluto.transactions.create_payment(
    CreateTransactionRequest(
        amount=4750,            # $47.50 in cents
        currency="usd",
        payment_method_type="card",
        description="Order #1001",
    ),
    idempotency_key="order_1001",
)

print(txn.data.id, txn.client_secret)
```

## Configuration

```python
PlutoPay(
    api_key="sk_live_...",                  # required
    base_url="https://plutopayus.com/api",  # optional
    max_retries=2,                           # optional — retries on 429/5xx
)
```

Authentication is your **secret** key as a Bearer token, set once at construction.

## Resources

`pluto.transactions`, `pluto.checkout`, `pluto.payment_links`, `pluto.refunds`, `pluto.terminal`, `pluto.customers`, `pluto.payouts`, `pluto.disputes`, `pluto.merchant`, `pluto.webhook_endpoints`.

```python
from plutopay.models.create_checkout_session_request import CreateCheckoutSessionRequest

session = pluto.checkout.create_checkout_session(
    CreateCheckoutSessionRequest(amount=4750, currency="usd", success_url="https://you/thanks")
)
print(session.data.url)
```

## Errors

Non-2xx responses raise `plutopay.exceptions.ApiException`, which carries the canonical error envelope in `.body`:

```python
import json
from plutopay.exceptions import ApiException

try:
    pluto.transactions.create_payment(req)
except ApiException as e:
    error = json.loads(e.body).get("error", {})
    # error["type"], error["message"], error["code"], error["param"]
    print(e.status, error)
```

## Verifying webhooks

```python
from plutopay import webhook

# Flask example — use the RAW request body
@app.post("/webhooks/plutopay")
def plutopay_webhook():
    try:
        event = webhook.construct_event(
            request.get_data(as_text=True),
            request.headers.get("X-PlutoPay-Signature", ""),
            os.environ["PLUTOPAY_WEBHOOK_SECRET"],
        )
    except ValueError:
        return "invalid signature", 400

    if event["type"] == "payment.succeeded":
        ...  # fulfill the order
    return "", 200
```

`webhook.verify_signature(raw_body, header, secret)` is also available if you only need the boolean check.

## Regenerating

The API client is generated from `openapi.yaml` (the single source of truth):

```bash
bash scripts/generate.sh
```

## License

[MIT](./LICENSE)
