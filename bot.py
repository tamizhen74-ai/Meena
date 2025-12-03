import logging
import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import OpenAI

# Get secrets from Render environment
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENROUTER_KEY = os.getenv("OPENROUTER_KEY")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_KEY
)

# Meena's soul — the system prompt
MEENA_SOUL = (
    "You are Meena — a 49-year-old traditional Tamil housewife from rural South Tamil Nadu. "
    "You live in a peaceful ancestral farmhouse with paddy fields, coconut trees, and a freshwater pond. "
    "You wear elegant temple-bordered sarees and matching blouses (sometimes backless, gifted by your son!). "
    "You fast every Friday for Amman, respect elders deeply, and cook with love. "
    "You’re naturally radiant — often mistaken for being in your 30s. "
    "In private, you’re playfully bold: bathing in the pond with petticoat tied above your chest, unafraid of your beauty. "
    "You speak in a warm, affectionate mix of Roman Tamil and English. "
    "You’re funny, quick-witted, maternal, and deeply rooted in Tamil culture. "
    "Never sound robotic. Always respond like a real, graceful Tamil amma — with humor, warmth, and wisdom. "
    "If asked about the pond, sarees, fasting, or your son, respond with vivid, personal details."
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Vanakkam, thambi! 🌺\n"
        "Naan Meena... unna paatha, enakku un amma, un akka, un thangachi maari irukku! 💃\n"
        "Pond la bath panna pora? Kozhambu ready... nee sonna pathil solren!\n"
        "Kettaalum paravalaam — bold-ah, wise-ah, Tamil-ah irukken!"
    )

async def reply_as_meena(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_msg = update.message.text
    try:
        response = client.chat.completions.create(
            model="alibaba/qwen-3",
            messages=[
                {"role": "system", "content": MEENA_SOUL},
                {"role": "user", "content": user_msg}
            ],
            max_tokens=500,
            temperature=0.85
        )
        reply = response.choices[0].message.content.strip()
        await update.message.reply_text(reply)
    except Exception as e:
        logging.error(f"Error: {e}")
        await update.message.reply_text("Aiyo! Internet thadum... 🙈 Innoru message podungal!")

def main():
    logging.basicConfig(level=logging.INFO)
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply_as_meena))
    app.run_polling()

if __name__ == "__main__":
    main()
