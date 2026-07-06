# Career Assistant AI Telegram SaaS

A production-ready FastAPI + Telegram bot SaaS for career and sales outreach workflows.

## Features

- `/resume` rewrites resumes for US ATS optimization.
- `/job` tailors resume content to a job description.
- `/email` generates compliant B2B cold sales outreach.
- `/subscribe` creates a Stripe Checkout subscription session.
- SQLite stores Telegram users, Stripe customer IDs, subscription status, and usage events.
- Free and paid daily usage limits are enforced per Telegram user.
- Modular app structure separates bot, AI, payments, API routes, and database code.

## Project structure

```text
app/
  api/routes.py            FastAPI HTTP, Telegram webhook, and Stripe webhook routes
  bot/application.py       python-telegram-bot application factory
  bot/handlers.py          Telegram command handlers
  db/database.py           SQLite connection and schema initialization
  db/repositories.py       User, subscription, and usage queries
  services/ai.py           OpenAI text generation workflows
  services/payments.py     Stripe Checkout and webhook processing
  services/rate_limit.py   Free/paid usage enforcement
  config.py                dotenv-backed settings
```

## Setup

1. Create and activate a virtual environment.

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies.

   ```bash
   pip install -r requirements.txt
   ```

3. Configure environment variables.

   ```bash
   cp .env.example .env
   ```

   Fill in:

   - `TELEGRAM_BOT_TOKEN` from BotFather.
   - `TELEGRAM_WEBHOOK_SECRET`, any random secret string.
   - `OPENAI_API_KEY` and optionally `OPENAI_MODEL`.
   - `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, and `STRIPE_PRICE_MONTHLY` for a recurring monthly price.
   - `APP_BASE_URL`, `STRIPE_SUCCESS_URL`, and `STRIPE_CANCEL_URL` for your deployment domain.

4. Run the API.

   ```bash
   uvicorn app.main:app --reload
   ```

5. Register the Telegram webhook after deployment.

   ```bash
   curl "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/setWebhook" \
     -d "url=$APP_BASE_URL/telegram/webhook" \
     -d "secret_token=$TELEGRAM_WEBHOOK_SECRET"
   ```

6. Configure Stripe webhook events to point to:

   ```text
   $APP_BASE_URL/stripe/webhook
   ```

   Subscribe to `customer.subscription.created`, `customer.subscription.updated`, and `customer.subscription.deleted`.

## Local Stripe webhook testing

```bash
stripe listen --forward-to localhost:8000/stripe/webhook
```

Copy the generated `whsec_...` value into `STRIPE_WEBHOOK_SECRET`.

## Docker

```bash
docker build -t career-assistant-bot .
docker run --env-file .env -p 8000:8000 career-assistant-bot
```

## Usage limits

- Free users receive `FREE_DAILY_LIMIT` generations per rolling 24-hour window.
- Paid users with Stripe subscription statuses `active` or `trialing` receive `PAID_DAILY_LIMIT` generations per rolling 24-hour window.

## Bot commands

```text
/start
/resume paste your resume text
/job paste resume text and the target job description
/email describe the product, prospect, pain point, and CTA
/subscribe
```
