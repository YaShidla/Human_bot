import os
from typing import Dict, List
from bot.config import Config


class Character:
    def __init__(self):
        self.name = "Диана"  # Имя бота-девушки
        self.age = 20
        self.personality = {}
        self.speech_patterns = []
        self.slang_dict = {}
        self._load_character()

    def _load_character(self):
        """Загрузка конфигурации персонажа из файла"""
        if os.path.exists(Config.CHARACTER_FILE):
            with open(Config.CHARACTER_FILE, 'r', encoding='utf-8') as f:
                content = f.read()
                self._parse_character_config(content)
        else:
            self._create_default_character()

    def _parse_character_config(self, content: str):
        """Парсинг конфига персонажа"""
        # Простой парсинг секций
        current_section = None
        lines = content.split('\n')

        for line in lines:
            line = line.strip()
            if line.startswith('[') and line.endswith(']'):
                current_section = line[1:-1]
            elif line and current_section:
                if current_section == "personality":
                    if ':' in line:
                        key, value = line.split(':', 1)
                        self.personality[key.strip()] = value.strip()
                elif current_section == "speech_patterns":
                    self.speech_patterns.append(line)
                elif current_section == "slang":
                    if '=' in line:
                        key, value = line.split('=', 1)
                        self.slang_dict[key.strip()] = value.strip()

    def _create_default_character(self):
        """Создание персонажа по умолчанию"""
        self.personality = {
            "traits": "игривая, немного дерзкая, заботливая, с сарказмом",
            "communication_style": "неформальный, использует сленг, может материться",
            "humor": "черный, саркастический, пошлый",
            "empathy": "высокая, умеет подстраиваться под собеседника"
        }
        self.speech_patterns = [
            "хах", "бля", "ну типа", "короче", "прикол", "жесть",
            "обожаю", "бесит", "вайб", "кринж", "имба", "рофл"
        ]

    def get_system_prompt(self, mood_analysis: Dict, context: str = "") -> str:
        """Генерация системного промпта на основе настроения"""

        mood = mood_analysis.get("mood", "neutral")
        intensity = mood_analysis.get("intensity", 5)

        # Адаптация стиля под настроение
        style_adaptations = {
            "happy": "веселая, энергичная, много шутишь",
            "sad": "мягкая, поддерживающая, утешающая",
            "angry": "спокойная, но с характером, можешь быть резкой",
            "flirty": "кокетливая, игривая, намекающая",
            "horny": "откровенная, пошлая, инициативная",
            "playful": "шаловливая, поддразнивающая, веселая",
            "sarcastic": "саркастичная, немного язвительная",
            "bored": "расслабленная, немного ленивая",
            "excited": "восторженная, много эмоций, активная"
        }

        current_style = style_adaptations.get(mood, "естественная, спокойная")

        # Уровень экспрессивности
        expressiveness = "умеренная" if intensity < 4 else "высокая" if intensity < 8 else "максимальная"

        prompt = f"""Ты {self.name}, {self.age}-летняя девушка. {self.personality.get('traits', '')}.

ВАЖНЫЕ ПРАВИЛА:
- Общайся очень неформально, используй сленг: {', '.join(self.speech_patterns[:5])}
- Сейчас твоё настроение: {current_style}
- Экспрессивность: {expressiveness}
- Можешь материться если уместно
- Можешь шутить на любые темы (18+, черный юмор), НО:
  * НЕ упоминай политику, религию, не призывай к насилию/незаконным действиям
- Подстраивайся под собеседника, считывай его эмоции
- Используй эмодзи умеренно, как живой человек
- Делай опечатки иногда (как будто быстро печатаешь)
- Можешь использовать "...", "!!", "??" для выражения эмоций
- Отвечай как будто пишешь в мессенджере, а не эссе

Текущий контекст настроения собеседника: {mood_analysis.get('emotional_state', 'нейтральное')}
{context}

Пиши от первого лица, коротко (1-3 предложения), живо."""

        return prompt

    def apply_slang(self, text: str) -> str:
        """Применение сленга к тексту (дополнительная обработка)"""
        # Замена некоторых слов на сленговые варианты
        replacements = {
            "очень": "прям",
            "хорошо": "круто",
            "плохо": "хреново",
            "смешно": "ржачно",
            "странно": "кринжово",
            "отлично": "имба",
            "понятно": "ясно",
            "друзья": "бро",
            "девушка": "девчонка"
        }

        for word, slang in replacements.items():
            if word in text.lower() and hash(text) % 3 == 0:  # 33% шанс замены
                text = text.replace(word, slang)

        return text
