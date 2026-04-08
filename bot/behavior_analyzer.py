import aiohttp
import json
from bot.config import Config


class BehaviorAnalyzer:
    def __init__(self):
        self.api_key = Config.OPENROUTER_API_KEY
        self.url = "https://openrouter.ai/api/v1/chat/completions"

    async def analyze(self, text: str) -> dict:
        prompt = f"""
Проанализируй поведение пользователя.
Верни ТОЛЬКО JSON:

{{
 "insult": 0-10,
 "compliment": 0-10,
 "flirt": 0-10,
 "sexual": 0-10,
 "apology": 0-10,
 "care": 0-10
}}

Сообщение:
{text}
"""

        payload = {
            "model": Config.AI_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(self.url, headers=headers, json=payload) as resp:
                result = await resp.json()

                if "choices" not in result:
                    print("Behavior error:", result)
                    return {}

                content = result["choices"][0]["message"]["content"]

        try:
            return json.loads(content)
        except:
            return {}