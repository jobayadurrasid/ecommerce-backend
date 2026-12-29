"""Demo checkout: lets the full payment flow run without gateway accounts.

Only active when PAYMENT_DEMO_MODE is on AND the provider has no API keys, so
it can never complete a payment for a provider that is really configured.
"""
from html import escape
from typing import Optional
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from app.core.config import settings
from app.models.order import Order
from app.models.payment import Payment, PaymentProvider

MOCK_PREFIXES = {
    PaymentProvider.STRIPE: "pi_mock_",
    PaymentProvider.BKASH: "BKASH_MOCK_",
}


def is_demo_enabled(provider: PaymentProvider) -> bool:
    if not settings.PAYMENT_DEMO_MODE:
        return False
    if provider == PaymentProvider.STRIPE:
        return not settings.STRIPE_SECRET_KEY
    return not (settings.BKASH_APP_KEY or settings.BKASH_APP_SECRET)


def is_demo_payment(payment: Payment) -> bool:
    return is_demo_enabled(payment.provider) and (payment.transaction_id or "").startswith(
        MOCK_PREFIXES[payment.provider]
    )


def demo_checkout_url(payment: Payment) -> str:
    return f"{settings.PUBLIC_BASE_URL.rstrip('/')}/api/v1/payments/demo/{payment.id}"


def build_return_url(return_url: Optional[str], payment: Payment) -> Optional[str]:
    """Adds payment_id and status to the shop's return URL (http/https only)."""
    if not return_url:
        return None
    parts = urlsplit(return_url)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        return None
    query = parse_qsl(parts.query, keep_blank_values=True)
    query += [("payment_id", str(payment.id)), ("status", payment.status.value)]
    return urlunsplit(parts._replace(query=urlencode(query)))


def render_demo_page(payment: Payment, order: Order) -> str:
    if payment.status.value == "pending":
        action = f"/api/v1/payments/demo/{payment.id}"
        body = "".join(
            f'<form method="post" action="{action}/{outcome}"><button class="{outcome}">{label}</button></form>'
            for outcome, label in (
                ("success", "Pay (demo)"),
                ("fail", "Simulate failed payment"),
                ("cancel", "Cancel"),
            )
        )
    else:
        body = f"<p>Payment status: <strong>{escape(payment.status.value)}</strong></p>"

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Demo payment</title>
<style>
body{{font-family:system-ui,sans-serif;background:#f3f4f6;color:#111827;margin:0;padding:40px 16px}}
main{{max-width:380px;margin:auto;background:#fff;border-radius:12px;padding:24px;box-shadow:0 1px 4px #0002}}
.notice{{background:#fef3c7;color:#78350f;padding:10px 12px;border-radius:8px;font-size:14px}}
.amount{{font-size:30px;font-weight:700;margin:8px 0 20px}}
button{{width:100%;padding:12px;margin-top:10px;border:1px solid #9ca3af;border-radius:8px;background:#fff;color:#111827;font-size:16px;cursor:pointer}}
.success{{background:#166534;border-color:#166534;color:#fff}}
</style></head><body><main>
<p class="notice"><strong>Demo only.</strong> No real money is charged. This page is not run by Stripe or bKash.</p>
<p>Order {escape(order.order_number)}<br>Method: {escape(payment.provider.value)}</p>
<p class="amount">{payment.amount:.2f} {escape(payment.currency)}</p>
{body}
</main></body></html>"""
