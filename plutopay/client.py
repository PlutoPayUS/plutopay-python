"""High-level PlutoPay client — groups every resource API behind one object."""
from __future__ import annotations

import urllib3

from plutopay.configuration import Configuration
from plutopay.api_client import ApiClient
from plutopay.api.transactions_api import TransactionsApi
from plutopay.api.checkout_api import CheckoutApi
from plutopay.api.payment_links_api import PaymentLinksApi
from plutopay.api.refunds_api import RefundsApi
from plutopay.api.terminal_api import TerminalApi
from plutopay.api.customers_api import CustomersApi
from plutopay.api.payouts_api import PayoutsApi
from plutopay.api.disputes_api import DisputesApi
from plutopay.api.merchant_api import MerchantApi
from plutopay.api.webhook_endpoints_api import WebhookEndpointsApi


class PlutoPay:
    """The PlutoPay API client.

    Example:
        from plutopay.client import PlutoPay
        from plutopay.models.create_transaction_request import CreateTransactionRequest

        pluto = PlutoPay(api_key="sk_live_...")
        txn = pluto.transactions.create_payment(
            CreateTransactionRequest(amount=4750, currency="usd"),
            idempotency_key="order_1001",
        )
    """

    def __init__(self, api_key: str, base_url: str = "https://plutopayus.com/api", max_retries: int = 2):
        if not api_key:
            raise ValueError("PlutoPay: api_key is required")

        config = Configuration(host=base_url, access_token=api_key)
        # Automatic retries with backoff on 429/5xx (honors Retry-After).
        config.retries = urllib3.Retry(
            total=max_retries,
            backoff_factor=0.5,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=None,  # retry all verbs — our writes are idempotent via Idempotency-Key
            respect_retry_after_header=True,
        )
        client = ApiClient(config)

        self.transactions = TransactionsApi(client)
        self.checkout = CheckoutApi(client)
        self.payment_links = PaymentLinksApi(client)
        self.refunds = RefundsApi(client)
        self.terminal = TerminalApi(client)
        self.customers = CustomersApi(client)
        self.payouts = PayoutsApi(client)
        self.disputes = DisputesApi(client)
        self.merchant = MerchantApi(client)
        self.webhook_endpoints = WebhookEndpointsApi(client)
