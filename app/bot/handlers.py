from telegram import Update
from telegram.ext import ContextTypes

from app.db.database import get_db
from app.db.repositories import get_user, is_paid, upsert_user
from app.services.ai import AIService
from app.services.payments import PaymentService
from app.services.rate_limit import RateLimitExceeded, check_and_record_usage

HELP = """
Welcome to Career Assistant AI.

Commands:
/start - Create your account and view status
/resume <resume text> - Rewrite for US ATS optimization
/job <resume + job description> - Tailor your resume to a job
/email <context> - Generate a B2B cold email
/subscribe - Upgrade to the monthly paid plan
""".strip()


def _payload(update: Update, command: str) -> str:
    text = update.effective_message.text or ""
    return text.replace(command, "", 1).strip()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    async with get_db() as db:
        await upsert_user(db, update.effective_user)
        user = await get_user(db, update.effective_user.id)
    status = "paid" if is_paid(user) else "free"
    await update.message.reply_text(f"{HELP}\n\nYour current tier: {status}.")


async def _run_ai(update: Update, feature: str, payload: str, generator) -> None:
    if not payload:
        await update.message.reply_text(f"Please send text after /{feature}.")
        return
    async with get_db() as db:
        await upsert_user(db, update.effective_user)
        user = await get_user(db, update.effective_user.id)
        try:
            await check_and_record_usage(db, user, feature)
        except RateLimitExceeded as exc:
            await update.message.reply_text(str(exc))
            return
    await update.message.reply_text("Working on it...")
    try:
        result = await generator(payload)
    except Exception:
        await update.message.reply_text("Generation failed. Please try again later.")
        return
    await update.message.reply_text(result[:4096])


async def resume(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _run_ai(update, "resume", _payload(update, "/resume"), AIService().rewrite_resume)


async def job(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _run_ai(update, "job", _payload(update, "/job"), AIService().tailor_to_job)


async def email(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await _run_ai(update, "email", _payload(update, "/email"), AIService().cold_email)


async def subscribe(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    async with get_db() as db:
        await upsert_user(db, update.effective_user)
        user = await get_user(db, update.effective_user.id)
        if is_paid(user):
            await update.message.reply_text("You already have an active paid subscription.")
            return
        try:
            url = await PaymentService().create_checkout_session(db, user)
        except Exception:
            await update.message.reply_text("Could not create a Stripe checkout session. Please try again later.")
            return
    await update.message.reply_text(f"Subscribe here: {url}")
