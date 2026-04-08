import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Telegram
    BOT_TOKEN = os.getenv("BOT_TOKEN")

    # OpenRouter (для Qwen/Llama)
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
    AI_MODEL = os.getenv("AI_model") #"meta-llama/llama-3.3-70b-instruct:free"  # или meta-llama/llama-3.3-70b-instruct

    # Альтернативные модели для разных задач
    MOOD_ANALYSIS_MODEL = os.getenv("AI_model") #"dmeta-llama/llama-3.3-70b-instruct:free"  # Легкая модель для анализа настроения
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATA_DIR = os.path.join(BASE_DIR, "data")  # ВОТ ЭТОЙ СТРОКИ НЕ ХВАТАЛО
    DIALOGUES_DIR = os.path.join(DATA_DIR, "dialogues")

    # Настройки бота
    MAX_HISTORY = 50  # сколько сообщений помнить в контексте
    TYPING_SIMULATION = True
    MIN_TYPING_DELAY = 1.0
    MAX_TYPING_DELAY = 4.0

    # Настройки ответов
    MAX_MESSAGES_BATCH = 3  # максимум сообщений подряд от бота
    MESSAGE_BREAK_DELAY = 0.5  # задержка между сообщениями в батче

    # Фильтры тем
    ALLOW_MAT = True
    ALLOW_ADULT = True
    ALLOW_BLACK_HUMOR = True
    BLOCK_POLITICS = True
    BLOCK_ILLEGAL = True
    BLOCK_RELIGION_EXTREME = True

    # Пути к файлам
    CHARACTER_FILE = "data/characters/character_config.txt"
    DIALOGUES_DIR = "data/dialogues/"
    MEMORY_FILE = "data/user_memories.json"

    # Настройки обучения
    LEARNING_ENABLED = True
    SIMILARITY_THRESHOLD = 0.75  # порог схожести для поиска похожих диалогов
