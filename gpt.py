from google import genai
import asyncio


class ChatGptService:
    def __init__(self, token):
        self.client = genai.Client(api_key=token)
        self.model_id = "models/gemini-flash-latest"
        # Створюємо список для зберігання історії (як у курсі)
        self.message_list = []

    async def send_message_list(self) -> str:
        # Перетворюємо наш список у формат, який розуміє Google Gemini
        # Google очікує історію та нове повідомлення окремо,
        # або просто перелік повідомлень у форматі contents
        try:
            # Останнє повідомлення — це запит користувача
            user_message = self.message_list[-1]["content"]

            # Всі попередні — це контекст (інструкція знаменитості)
            # Для простоти ми склеїмо інструкцію та історію
            context = ""
            for msg in self.message_list[:-1]:
                context += msg["content"] + "\n\n"

            response = await asyncio.to_thread(
                self.client.models.generate_content,
                model=self.model_id,
                contents=context + user_message
            )

            response_text = response.text if response.text else "Зірка мовчить..."

            # Додаємо відповідь моделі в історію, щоб вона пам'ятала, що казала
            self.message_list.append({"role": "model", "content": response_text})
            return response_text

        except Exception as e:
            return f"Помилка моделі: {str(e)}"

    def set_prompt(self, prompt_text: str):
        # Очищуємо історію та додаємо нову роль (як у курсі)
        self.message_list.clear()
        self.message_list.append({"role": "system", "content": prompt_text})

    async def add_message(self, message_text: str) -> str:
        # Додаємо повідомлення користувача в список
        self.message_list.append({"role": "user", "content": message_text})
        return await self.send_message_list()

    async def send_question(self, prompt_text: str, message_text: str) -> str:
        # Повна заміна контексту для разового питання
        self.set_prompt(prompt_text)
        return await self.add_message(message_text)