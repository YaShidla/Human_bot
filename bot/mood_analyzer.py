from typing import Dict
from bot.ai_client import AIClient


class MoodAnalyzer:
    def __init__(self):
        self.ai = AIClient()
        self.mood_history = {}  # user_id -> list of moods

    async def analyze(self, user_id: int, text: str) -> Dict:
        """Анализ настроения с учетом истории"""

        current_mood = await self.ai.analyze_mood(text)

        # Сохраняем историю
        if user_id not in self.mood_history:
            self.mood_history[user_id] = []
        self.mood_history[user_id].append(current_mood)

        # Храним только последние 5 настроений
        self.mood_history[user_id] = self.mood_history[user_id][-15:]

        # Вычисляем тренд настроения
        if len(self.mood_history[user_id]) >= 2:
            avg_intensity = sum(m["intensity"] for m in self.mood_history[user_id]) / len(self.mood_history[user_id])
            current_mood["trend"] = "rising" if current_mood["intensity"] > avg_intensity else "falling" if \
            current_mood["intensity"] < avg_intensity else "stable"
        else:
            current_mood["trend"] = "stable"

        return current_mood

    def get_dominant_mood(self, user_id: int) -> str:
        """Получить доминирующее настроение пользователя"""
        if user_id not in self.mood_history or not self.mood_history[user_id]:
            return "neutral"

        from collections import Counter
        moods = [m["mood"] for m in self.mood_history[user_id]]
        return Counter(moods).most_common(1)[0][0]
