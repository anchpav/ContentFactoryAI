import stripe

from app.config import get_settings
from app.db.repositories import get_user_by_customer, set_customer_id, set_subscription_status


class PaymentService:
    def __init__(self) -> None:
        settings = get_settings()
        stripe.api_key = settings.stripe_secret_key
        self.settings = settings

    async def create_checkout_session(self, db, user) -> str:
        customer_id = user["stripe_customer_id"]
        if not customer_id:
            customer = stripe.Customer.create(
                metadata={"telegram_id": str(user["telegram_id"])},
                name=user["first_name"] or None,
            )
            customer_id = customer.id
            await set_customer_id(db, user["telegram_id"], customer_id)

        session = stripe.checkout.Session.create(
            mode="subscription",
            customer=customer_id,
            line_items=[{"price": self.settings.stripe_price_monthly, "quantity": 1}],
            success_url=self.settings.stripe_success_url,
            cancel_url=self.settings.stripe_cancel_url,
            metadata={"telegram_id": str(user["telegram_id"])},
        )
        return session.url

    async def handle_webhook(self, db, payload: bytes, signature: str | None) -> None:
        event = stripe.Webhook.construct_event(payload, signature, self.settings.stripe_webhook_secret)
        if event["type"] in {"customer.subscription.created", "customer.subscription.updated", "customer.subscription.deleted"}:
            subscription = event["data"]["object"]
            customer_id = subscription["customer"]
            user = await get_user_by_customer(db, customer_id)
            if user:
                await set_subscription_status(db, user["telegram_id"], subscription["status"])
