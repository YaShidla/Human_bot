import os
import random


class DialogueMemory:
    def __init__(self):
        self.user_contexts = {}
        self.learned_examples = []
        self.user_stats = {}
        self._load_base_examples()

    # =========================
    # ИНИЦИАЛИЗАЦИЯ
    # =========================

    def _default_stats(self):
        return {
            "trust": 30,
            "respect": 50,
            "affection": 20,
            "flirt": 10,
            "sexual": 0,
            "aggression": 0,
            "fun": 30,
            "attachment": 0,
        }

    # 🔥 алиас для старого кода
    def apply_ai_behavior(self, user_id, analysis):
        self.apply_behavior(user_id, analysis)

    def reset_user_memory(self, user_id):
        self.user_contexts[user_id] = []
        self.user_stats[user_id] = self._default_stats()

    def get_stats(self, user_id):
        if user_id not in self.user_stats:
            self.user_stats[user_id] = self._default_stats()
        return self.user_stats[user_id]
    # 🔥 алиас для старого кода
    def get_user_stats(self, user_id):
        return self.get_stats(user_id)
    # =========================
    # ИЗМЕНЕНИЕ ШКАЛ
    # =========================

    def apply_behavior(self, user_id, analysis: dict):
        stats = self.get_stats(user_id)

        insult = analysis.get("insult", 0)
        compliment = analysis.get("compliment", 0)
        flirt = analysis.get("flirt", 0)
        sexual = analysis.get("sexual", 0)
        apology = analysis.get("apology", 0)
        care = analysis.get("care", 0)

        if insult > 5:
            stats["aggression"] += insult
            stats["respect"] -= insult
            stats["trust"] -= insult

        if compliment > 3:
            stats["affection"] += compliment
            stats["trust"] += compliment // 2

        if flirt > 3:
            stats["flirt"] += flirt
            stats["trust"] += 2

        if care > 3:
            stats["trust"] += care
            stats["affection"] += care

        if apology > 3:
            stats["aggression"] -= apology
            stats["trust"] += apology

        if sexual > 4:
            stats["sexual"] += sexual

        self._clamp(stats)

    def _clamp(self, stats):
        for k in stats:
            stats[k] = max(0, min(100, stats[k]))

    # =========================
    # КОНТЕКСТ
    # =========================

    def add_message(self, user_id, role, content):
        if user_id not in self.user_contexts:
            self.user_contexts[user_id] = []

        self.user_contexts[user_id].append({
            "role": role,
            "content": content
        })

        if len(self.user_contexts[user_id]) > 20:
            self.user_contexts[user_id] = self.user_contexts[user_id][-20:]

    # 🔥 алиас для старого кода
    def add_to_context(self, user_id, role, content):
        self.add_message(user_id, role, content)

    def get_context(self, user_id):
        return self.user_contexts.get(user_id, [])

    # =========================
    # СТИЛЬ
    # =========================

    def _load_base_examples(self):
        path = "bot/my_chats.txt"
        if not os.path.exists(path):
            return

        with open(path, "r", encoding="utf-8") as f:
            data = f.read()

        examples = [x.strip() for x in data.split("===\n") if x.strip()]
        self.learned_examples.extend(examples)

    def get_style_examples(self, limit=12):
        if not self.learned_examples:
            return ""

        samples = random.sample(
            self.learned_examples,
            min(len(self.learned_examples), limit)
        )

        return "\n---\n".join(samples)

    def learn_from_reply(self, reply):
        self.learned_examples.append(reply)

        if len(self.learned_examples) > 500:
            self.learned_examples = self.learned_examples[-500:]

    # =========================
    # ЕСТЕСТВЕННОЕ ОСТЫВАНИЕ
    # =========================

    def apply_decay(self, user_id):
        stats = self.get_stats(user_id)

        decay_map = {
            "aggression": 0.85,
            "flirt": 0.90,
            "sexual": 0.88,
            "affection": 0.95
        }

        for key, factor in decay_map.items():
            stats[key] = int(stats[key] * factor)

        # trust и respect почти не трогаем
        stats["trust"] = int(stats["trust"] * 0.99)
        stats["respect"] = int(stats["respect"] * 0.995)

        self._clamp(stats)

    # =========================
    # СОВМЕСТИМОСТЬ СО СТАРЫМ КОДОМ
    # =========================

    def update_stat(self, user_id, stat_name, value):
        stats = self.get_stats(user_id)

        if stat_name not in stats:
            return  # игнорируем старые несуществующие шкалы

        stats[stat_name] += value
        self._clamp(stats)