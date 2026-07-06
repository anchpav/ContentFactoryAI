from telegram.ext import Application, CommandHandler

from app.bot import handlers
from app.config import get_settings


def build_bot_application() -> Application:
    app = Application.builder().token(get_settings().telegram_bot_token).build()
    app.add_handler(CommandHandler("start", handlers.start))
    app.add_handler(CommandHandler("resume", handlers.resume))
    app.add_handler(CommandHandler("job", handlers.job))
    app.add_handler(CommandHandler("email", handlers.email))
    app.add_handler(CommandHandler("subscribe", handlers.subscribe))
    return app
