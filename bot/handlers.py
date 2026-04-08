import asyncio
from telegram import Update
from telegram.constants import ChatAction
from bot.behavior_analyzer import BehaviorAnalyzer


class BotHandlers:
    def __init__(self, ai_client, memory):
        self.ai = ai_client
        self.memory = memory
        self.behavior_analyzer = BehaviorAnalyzer()

    async def clear_context(self, update: Update, context):
        user_id = update.effective_user.id
        self.memory.reset_user_memory(user_id)
        await update.message.reply_text("ок, все стерла.")

    async def start_command(self, update: Update, context):
        user_id = update.effective_user.id
        self.memory.reset_user_memory(user_id)
        await update.message.reply_text("ну привет. начнем сначала?")

    async def handle_message(self, update: Update, context):
        user_id = update.effective_user.id
        text = update.message.text

        self.memory.add_to_context(user_id, "user", text)

        # 🔥 AI анализ поведения
        analysis = await self.behavior_analyzer.analyze(text)
        self.memory.apply_ai_behavior(user_id, analysis)

        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action=ChatAction.TYPING
        )

        await asyncio.sleep(1)

        response = await self.ai.get_response(user_id, text)

        if not response:
            response = "..."

        self.memory.add_to_context(user_id, "assistant", response)

        await update.message.reply_text(response.lower())