import aiohttp
import json
from bot.config import Config


class AIClient:
    def __init__(self, memory):
        self.memory = memory
        self.api_key = Config.OPENROUTER_API_KEY
        self.url = "https://openrouter.ai/api/v1/chat/completions"

    async def get_response(self, user_id, user_text):

        try:
            # 🔥 естественное остывание
            self.memory.apply_decay(user_id)

            stats = self.memory.get_stats(user_id)
            context = self.memory.get_context(user_id)
            style_examples = self.memory.get_style_examples(limit=6)

            # формируем текст контекста
            context_text = ""
            for msg in context[-8:]:
                role = "ты" if msg["role"] == "assistant" else "пользователь"
                context_text += f"{role}: {msg['content']}\n"

            prompt = f"""
ты девушка с характером.
пиши только на русском.
маленькими буквами.
1-3 предложения максимум.
никакой официальщины.
если тебя оскорбляют — не терпи.

текущие шкалы:
trust: {stats["trust"]}
respect: {stats["respect"]}
affection: {stats["affection"]}
flirt: {stats["flirt"]}
sexual: {stats["sexual"]}
aggression: {stats["aggression"]}

примеры твоего стиля:
{style_examples}

контекст диалога:
{context_text}

сообщение пользователя:
{user_text}

верни ТОЛЬКО JSON:

{{
  "reply": "твой ответ",
  "behavior": {{
      "insult": 0-10,
      "compliment": 0-10,
      "flirt": 0-10,
      "sexual": 0-10,
      "apology": 0-10,
      "care": 0-10
  }}
}}
"""

            payload = {
                "model": Config.AI_MODEL,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7,
                "max_tokens": 300
            }

            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(self.url, headers=headers, json=payload) as resp:

                    if resp.status != 200:
                        print("AI API ERROR:", await resp.text())
                        return "что-то тупит, скажи ещё раз"

                    result = await resp.json()

                    if "choices" not in result:
                        print("AI BAD RESPONSE:", result)
                        return "я зависла немного"

                    content = result["choices"][0]["message"]["content"]

            # 🔥 пробуем распарсить JSON
            try:
                parsed = json.loads(content)
            except:
                print("JSON parse error:", content)
                return "ну ты меня сломал"

            reply = parsed.get("reply", "мне нечего сказать")
            behavior = parsed.get("behavior", {})

            # 🔥 применяем изменение шкал
            self.memory.apply_behavior(user_id, behavior)

            # 🔥 сохраняем в память
            self.memory.add_message(user_id, "assistant", reply)
            self.memory.learn_from_reply(reply)

            return reply

        except Exception as e:
            print("CRITICAL AI ERROR:", e)
            return "что-то я подвисла"