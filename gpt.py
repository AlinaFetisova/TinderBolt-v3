from google import genai
import asyncio


class ChatGptService:
    def __init__(self, token):
        self.client = genai.Client(api_key=token)
        self.model_id = "models/gemini-3.5-flash-lite"
        self.fallback_models = [
            "models/gemini-3.5-flash-lite",
            "models/gemini-flash-latest",
        ]
        # Створюємо список для зберігання історії (як у курсі)
        self.message_list = []

    def _is_retryable_error(self, error: Exception) -> bool:
        msg = str(error)
        return any(
            code in msg
            for code in ("503", "UNAVAILABLE", "429", "RESOURCE_EXHAUSTED", "500", "504")
        )

    async def _generate_with_retry(self, contents: str):
        models_to_try = [self.model_id] + [
            m for m in self.fallback_models if m != self.model_id
        ]
        delays = (1.0, 2.0, 4.0)
        last_error = None

        for model_name in models_to_try:
            for attempt, delay in enumerate(delays, start=1):
                try:
                    return await asyncio.to_thread(
                        self.client.models.generate_content,
                        model=model_name,
                        contents=contents,
                    )
                except Exception as e:
                    last_error = e
                    # 404 NOT_FOUND не має сенсу ретраїти — одразу перемикаємось на наступну модель
                    if "404" in str(e) or "NOT_FOUND" in str(e):
                        break
                    if not self._is_retryable_error(e):
                        raise
                    if attempt < len(delays):
                        await asyncio.sleep(delay)

        raise last_error

    async def send_message_list(self) -> str:
        try:
            if not self.message_list:
                return "Порожній запит."

            user_message = self.message_list[-1]["content"]

            context = ""
            for msg in self.message_list[:-1]:
                role = msg.get("role", "user")
                context += f"[{role}] {msg['content']}\n\n"

            response = await self._generate_with_retry(context + user_message)
            response_text = response.text if response.text else "Зірка мовчить..."

            self.message_list.append({"role": "model", "content": response_text})
            return response_text

        except Exception as e:
            if self._is_retryable_error(e):
                return (
                    "Сервіс ШІ зараз перевантажений (503). "
                    "Спробуй повторити запит за пів хвилини."
                )
            return f"Помилка моделі: {str(e)}"

    def set_prompt(self, prompt_text: str):
        self.message_list.clear()
        self.message_list.append({"role": "system", "content": prompt_text})

    async def add_message(self, message_text: str) -> str:
        self.message_list.append({"role": "user", "content": message_text})
        return await self.send_message_list()

    async def send_question(self, prompt_text: str, message_text: str) -> str:
        self.set_prompt(prompt_text)
        return await self.add_message(message_text)