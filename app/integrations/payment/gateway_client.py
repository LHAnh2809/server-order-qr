#ngân hàng
# app/integrations/payment/gateway_client.py
from dataclasses import dataclass
from typing import Optional

@dataclass
class PaymentInitResult:
    provider: str
    pay_url: str
    ref_id: str

class PaymentGatewayClient:
    """
    Client skeleton cho MoMo/ZaloPay/...:
    - init_payment
    - verify_webhook_signature
    - parse_webhook
    """
    def __init__(self, provider: str, api_key: str, secret: str, base_url: str):
        self.provider = provider
        self.api_key = api_key
        self.secret = secret
        self.base_url = base_url

    async def init_payment(self, amount: int, order_id: str, return_url: str, notify_url: str) -> PaymentInitResult:
        raise NotImplementedError("Implement per provider")

    def verify_webhook_signature(self, raw_body: bytes, headers: dict) -> bool:
        raise NotImplementedError("Implement per provider")

    def parse_webhook(self, raw_body: bytes) -> dict:
        raise NotImplementedError("Implement per provider")
