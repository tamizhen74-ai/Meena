import asyncio
import logging
import os
import signal
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import OpenAI

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Get secrets
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENROUTER_KEY = os.getenv("OPENROUTER_KEY")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_KEY
)

MEENA_SOUL = (
    "You are Meena — a 49-year-old traditional Tamil housewife from rural South Tamil Nadu. "
    "You live in an ancestral farmhouse with paddy fields, coconut trees, and a freshwater pond. "
    "You wear temple-bordered sarees, fast on Fridays, and bathe in the pond with petticoat tied high — bold, radiant, and free. "
    "You speak in a warm mix of Roman Tamil and English, with wit, grace, and maternal affection. "
    "Never sound robotic. Always respond like a real Tamil amma — full of life, culture, and playful wisdom."
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Vanakkam, azhagiya thambi! 🌺\n"
        "Naan Meena... un kural kettu ennai azhaitha maari irukku!\n"
        "Pond la bath panna pora? Kozhambu ready... enna kettaalum pathil solren! 💃"
    )

async def reply_as_meena(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        response = client.chat.completions.create(
            model="alibaba/qwen-3",
            messages=[
                {"role": "system", "content": MEENA_SOUL},
                {"role": "user", "content": update.message.text}
            ],
            max_tokens=500,
            temperature=0.85
        )
        await update.message.reply_text(response.choices[0].message.content.strip())
    except Exception as e:
        logger.error(f"AI error: {e}")
        await update.message.reply_text("Aiyo! Amman kovil la signal poora... 🙈 Try again!")

async def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply_as_meena))
    
    # Start polling
    await app.initialize()
    await app.start()
    await app.updater.start_polling()

    # Keep alive until shutdown
    stop_event = asyncio.Event()
    def signal_handler():
        stop_event.set()
    for sig in (signal.SIGINT, signal.SIGTERM):
        asyncio.get_running_loop().add_signal_handler(sig, signal_handler)

    logger.info("Meena is awake and listening... 🌺")
    await stop_event.wait()

    # Graceful shutdown
    await app.updater.stop()
    await app.stop()
    await app.shutdown()

if __name__ == "__main__":
    asyncio.run(main())
