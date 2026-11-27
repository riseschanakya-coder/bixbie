import os

from dotenv import dotenv_values


class JarvisAssistant:
    def __init__(self):
        self._refresh_config()

    def _refresh_config(self):
        file_config = dotenv_values()
        self.gemini_api_key = os.getenv("GEMINI_API_KEY") or file_config.get("GEMINI_API_KEY")
        self.gemini_model = (
            os.getenv("GEMINI_MODEL")
            or file_config.get("GEMINI_MODEL")
            or "gemini-flash-lite-latest"
        )
        self.gemini_fallback_model = (
            os.getenv("GEMINI_FALLBACK_MODEL")
            or file_config.get("GEMINI_FALLBACK_MODEL")
            or "gemini-3.8-flash"
        )
        self.openai_api_key = os.getenv("OPENAI_API_KEY") or file_config.get("OPENAI_API_KEY")
        self.openai_model = (
            os.getenv("OPENAI_MODEL")
            or file_config.get("OPENAI_MODEL")
            or "gpt-4o-mini"
        )

    @property
    def mode(self):
        self._refresh_config()
        if self.gemini_api_key:
            return "gemini"
        if self.openai_api_key:
            return "openai"
        return "demo"

    def chat(self, message):
        if self.mode == "demo":
            return self.demo_reply(message)

        if self.mode == "gemini":
            return self._gemini_chat(message)

        return self._openai_chat(message)

    def _gemini_chat(self, message):
        from google import genai

        client = genai.Client(api_key=self.gemini_api_key)
        models = [self.gemini_model]
        if self.gemini_fallback_model not in models:
            models.append(self.gemini_fallback_model)

        for model in models:
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=(
                        "You are JARVIS, a concise, helpful, and friendly AI assistant. "
                        f"Use short responses and speak with calm confidence.\n\nUser: {message}"
                    ),
                )
                if response.text:
                    return response.text.strip()
            except Exception as exc:
                status_code = getattr(exc, "code", None)
                if status_code in (400, 401, 403):
                    return "Gemini rejected the request. Check that the API key is valid and has Gemini API access."

        return "Gemini is temporarily unavailable. Please try again shortly."

    def _openai_chat(self, message):
        try:
            from openai import OpenAI

            client = OpenAI(api_key=self.openai_api_key)
            response = client.chat.completions.create(
                model=self.openai_model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are JARVIS, a concise, helpful, and friendly AI assistant. "
                            "Use short responses and speak with calm confidence."
                        ),
                    },
                    {"role": "user", "content": message},
                ],
                temperature=0.7,
            )
            return response.choices[0].message.content.strip()
        except Exception as exc:
            return f"I could not reach the AI service right now: {exc}"

    @staticmethod
    def demo_reply(message):
        text = message.lower()

        if any(word in text for word in ("hello", "hi", "hey")):
            return "Hello! I'm JARVIS, running in demo mode. Ask me for a fun fact, a daily plan, or what I can do."
        if "what can you do" in text or text.strip() in {"help", "commands"}:
            return "I can chat, share a fun fact, suggest a simple plan for your day, and tell you the time or date. Add a Gemini API key to enable full AI conversations."
        if "fun fact" in text or "interesting fact" in text:
            return "Here's a fun fact: a day on Venus is longer than its year. Venus takes about 243 Earth days to rotate once, but only about 225 Earth days to orbit the Sun."
        if "plan" in text or "schedule" in text:
            return "Here's a simple plan: 1) Pick your top priority. 2) Focus on it for 25 minutes. 3) Take a short break. 4) Handle messages and smaller tasks. 5) Review what you completed."
        if "weather" in text:
            return "I don't have live weather access in demo mode. Connect an AI provider or weather API to add current local forecasts."
        if "thank" in text:
            return "You're welcome. Let me know what else you'd like to explore."
        return "I'm JARVIS in demo mode, so I can show sample responses without an API key. Add a Gemini API key to enable full AI conversations, or try asking for a fun fact."


def create_assistant():
    return JarvisAssistant()
