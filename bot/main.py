import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters
from bot.config import Config
from bot.handlers import BotHandlers
from bot.ai_client import AIClient
from bot.dialogue_memory import DialogueMemory

logging.basicConfig(level=logging.INFO)

def main():
    if not Config.BOT_TOKEN:
        raise ValueError("Нет токена в .env")

    memory = DialogueMemory()
    ai = AIClient(memory)
    handlers = BotHandlers(ai, memory)

    app = ApplicationBuilder().token(Config.BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", handlers.start_command))
    app.add_handler(CommandHandler("clear", handlers.clear_context))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handlers.handle_message))

    print("--- СИСТЕМА ЗАПУЩЕНА ---")
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)

if __name__ == '__main__':
    main()