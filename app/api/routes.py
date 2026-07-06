from fastapi import APIRouter, Header, HTTPException, Request
from telegram import Update

from app.bot.application import build_bot_application
from app.config import get_settings
from app.db.database import get_db
from app.services.payments import PaymentService

router = APIRouter()
bot_app = build_bot_application()


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/telegram/webhook")
async def telegram_webhook(request: Request, x_telegram_bot_api_secret_token: str | None = Header(default=None)) -> dict[str, bool]:
    settings = get_settings()
    if settings.telegram_webhook_secret and x_telegram_bot_api_secret_token != settings.telegram_webhook_secret:
        raise HTTPException(status_code=401, detail="Invalid Telegram webhook secret")
    data = await request.json()
    update = Update.de_json(data, bot_app.bot)
    await bot_app.process_update(update)
    return {"ok": True}


@router.post("/stripe/webhook")
async def stripe_webhook(request: Request, stripe_signature: str | None = Header(default=None)) -> dict[str, bool]:
    payload = await request.body()
    async with get_db() as db:
        try:
            await PaymentService().handle_webhook(db, payload, stripe_signature)
        except Exception as exc:
            raise HTTPException(status_code=400, detail="Invalid Stripe webhook") from exc
    return {"ok": True}


@router.get("/billing/success")
async def billing_success() -> dict[str, str]:
    return {"message": "Subscription checkout completed. Return to Telegram."}


@router.get("/billing/cancel")
async def billing_cancel() -> dict[str, str]:
    return {"message": "Subscription checkout canceled."}
