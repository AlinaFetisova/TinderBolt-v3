import os
from dotenv import load_dotenv
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, CallbackQueryHandler
from gpt import ChatGptService
from util import *

# Завантажуємо змінні з файлу .env
load_dotenv()

# Підключаємо токени з .env
TOKEN = os.getenv("BOT_TOKEN")
GPT_TOKEN = os.getenv("GPT_TOKEN")

# Створюємо об'єкт для роботи з ChatGPT
chatgpt = ChatGptService(GPT_TOKEN)

async def start(update, context):
    #Очищаємо стан користувача при поверненні в меню
    context.user_data.clear()

    #Виводить текст з папки main.txt
    message = load_message("main")
    await send_photo(update,context, name="main" )
    await send_text(update, context, message)
    await show_main_menu(update, context, {
        "start": "Головне меню",
        "profile": "Генерація Tinder-профіля \uD83D\uDE0E",
        "opener": "Повідомлення для знайомства \uD83E\uDD70",
        "message": "Переписка від вашого імені \uD83D\uDE08",
        "date": "Спілкування з зірками \uD83D\uDD25",
        "coach": "Аналіз переписки та Red Flags \uD83D\uDFA9",
        "gpt": "Задати питання ChatGPT \uD83E\uDDE0",
    })

async def gpt(update, context):
    #Переведення в режим чата джпт
    context.user_data["mode"] = "gpt"
    await send_photo(update, context, name="gpt")
    message=load_message("gpt")
    await send_text(update, context, message)

async def gpt_dialog(update,context):
    text=update.message.text
    prompt=load_prompt("gpt")
    answer = await chatgpt.send_question(prompt, text)
    await send_text(update, context, answer)

async def date(update, context):
    context.user_data["mode"] = "date"
    message=load_message("date")
    await send_photo(update,context, name="date")
    await send_text_buttons(update, context, message, buttons={
        "date_grande": "Аріана Гранде",
        "date_robbie": "Марго Роббі",
        "date_zendaya": "Зендея",
        "date_gosling": "Райан Гослінг",
        "date_hardy": "Том Харді",
    })

async def date_button(update, context):
    #зберігання назва кнопки
    query=update.callback_query.data
    #щоб коли ти натиснув кнопку, вона не блимала
    await update.callback_query.answer()
    await send_photo(update, context, query)

    date_limits = {
        "date_grande": 5,
        "date_zendaya": 6,
        "date_gosling": 7,
        "date_robbie": 8,
        "date_hardy": 10,
    }

    turns = date_limits.get(query, 5)

    await send_text(update, context, text=f"Гарний вибір. \uD83D\uDE05 Ваша задача запросити співрозмовника на побачення за {turns} повідомлень! \uD83E\uDD70")
    #Програма бере назву зірки і йде в промт і зчитує інформацію
    prompt=load_prompt(query)
    #чат джпт зчитує інформацію і відповідає
    chatgpt.set_prompt(prompt)


async def date_dialog(update,context):
    text=update.message.text
    my_message=await send_text(update, context, text="Набирає повідомплення...")
    #Щоб повідомлення накопичувались
    answer=await chatgpt.add_message(text)
    #бот бере моє повідомлення(my_message) і редагує його текст на реальну відповідь від зірки
    await my_message.edit_text(answer)

async def message(update,context):
    context.user_data["mode"]="message"
    context.user_data["list"]=[]  # Список реплік для поточного користувача

    message=load_message("message")
    await send_photo(update,context,name="message")
    await send_text_buttons(update, context, message, buttons={
        "message_next": "Написати повідомлення",
        "message_date": "Запросити на побачення",
    })


async def message_dialog(update, context):
    text=update.message.text
    context.user_data.setdefault("list", []).append(text)

async def message_button(update,context):
    query=update.callback_query.data
    # щоб коли ти натиснув кнопку, вона не блимала
    await update.callback_query.answer()

    prompt=load_prompt(query)
    # Бот бере всі репліки, які ви до цього копіювали і скидали йому, і склеює їх в один великий текст
    user_chat_history="\n\n".join(context.user_data.get("list", []))
    #Бот одразу відправляє коротке повідомлення
    my_message=await send_text(update,context, text="Думаю над варіантами...")
    # Метод send_question відправляє нейромережі два шматки тексту: роль (як відповідати) та історію (вашу переписку)
    answer=await chatgpt.send_question(prompt, user_chat_history)
    #Як тільки ШІ видає результат, бот бере те саме повідомлення «Думаю над варіантами...» і змінює його текст на готову пораду.
    await my_message.edit_text(answer)

async def profile(update,context):
    context.user_data["mode"]="profile"
    context.user_data["user"]={}
    context.user_data["counter"]=0

    message=load_message("profile")
    await send_photo(update, context, name="profile")
    await send_text(update, context, message)
    await send_text(update, context, text="Як вас звати?")

async def profile_dialog(update,context):
    text=update.message.text
    context.user_data["counter"]+=1
    counter=context.user_data["counter"]
    user_info=context.user_data.setdefault("user", {})

    if counter == 1:
        user_info["name"]=text
        await send_text(update, context, text="Скільки вам років?")
    if counter == 2:
        user_info["age"]=text
        await send_text(update, context, text="Ким ви працюєте?")
    if counter == 3:
        user_info["occupation"]=text
        await send_text(update, context, text="Яке у вас хобі?")
    if counter == 4:
        user_info["hobby"]=text
        await send_text(update, context, text="Що вам не подобається в людях?")
    if counter == 5:
        user_info["annoys"]=text
        await send_text(update, context, text="Мета знайомства?")
    if counter == 6:
        user_info["goals"] = text
        prompt = load_prompt("profile")
        user_str = dialog_user_info_to_str(user_info)

        my_message = await send_text(update, context, text="ChatGPT генерує ваш профіль! Зачекайте кілька секунд")
        answer = await chatgpt.send_question(prompt, user_str)
        await my_message.edit_text(answer)
        context.user_data.pop("mode", None)
        context.user_data["counter"] = 0

async def opener(update, context):
    context.user_data["mode"] = "opener"
    context.user_data["user"] = {}
    context.user_data["counter"] = 0

    message = load_message("opener")
    await send_photo(update, context, name="opener")
    await send_text(update, context, message)
    await send_text(update, context, text="Ім'я партнера?")

async def opener_dialog(update, context):
    text = update.message.text
    context.user_data["counter"] += 1
    counter = context.user_data["counter"]
    user_info = context.user_data.setdefault("user", {})

    if counter == 1:
        user_info["name"] = text
        await send_text(update, context, text="Скільки років партнеру")
    if counter == 2:
        user_info["age"] = text
        await send_text(update, context, text="Оцініть зовнішність: 1-10 балів?")
    if counter == 3:
        user_info["handsome"] = text
        await send_text(update, context, text="Ким працює?")
    if counter == 4:
        user_info["occupation"] = text
        await send_text(update, context, text="Мета знайомства?")
    if counter == 5:
        user_info["goals"] = text
        prompt = load_prompt("opener")
        user_str = dialog_user_info_to_str(user_info)

        my_message = await send_text(update, context, text="ChatGPT генерує ваше повідомлення...")
        answer = await chatgpt.send_question(prompt, user_str)
        await my_message.edit_text(answer)

async def coach(update, context):
    context.user_data["mode"] = "coach"
    await send_photo(update, context, name="main")
    await send_text(update, context, text="🚩 **ШІ-Аналітик переписки**\n\nНадішліть сюди повідомлення або фразу співрозмовника, яка викликає сумніви або пересторогу. Я розберу прихований підтекст та знайду Red Flags!")

async def coach_dialog(update, context):
    text = update.message.text

    #Спеціальний системний промпт для аналізу
    prompt = (
        "Ти професійний психолог та коуч із романтичних стосунків. "
        "Проаналізуй надану фразу/повідомлення від співрозмовника. "
        "Структуруй відповідь за такими пунктами:\n"
        "1. 🕵️‍♂️ **Прихований підтекст:** (що людина має на увазі насправді)\n"
        "2. 🚩 **Red Flags / 🟩 Green Flags:** (чи є елементи маніпуляції, газайтингу або щирості)\n"
        "3. 📊 **Шкала безпеки спілкування:** (від 1/10 до 10/10)\n"
        "4. 💡 **Порада щодо відповіді:** (короткий варіант, як елегантно відповісти)"
    )

    my_message = await send_text(update, context, text="Аналізую повідомлення та шукаю підтекст...")
    answer = await chatgpt.send_question(prompt, text)
    await my_message.edit_text(answer)

async def hello(update, context):
    #Отримуємо поточний режим конкретного користувача
    mode = context.user_data.get("mode")

    if mode == "gpt":
        await gpt_dialog(update, context)
    elif mode == "date":
        await date_dialog(update, context)
    elif mode == "message":
        await message_dialog(update,context)
    elif mode == "profile":
        await profile_dialog(update, context)
    elif mode == "opener":
        await opener_dialog(update, context)
    elif mode == "coach":
        await coach_dialog(update, context)

if __name__ == '__main__':
    #Створення боту
    app = ApplicationBuilder().token(TOKEN).build()
    # 1. Обробка команди /start
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("gpt", gpt))
    app.add_handler(CommandHandler("date", date))
    app.add_handler(CommandHandler("message", message))
    app.add_handler(CommandHandler("profile", profile))
    app.add_handler(CommandHandler("opener", opener))
    app.add_handler(CommandHandler("coach", coach))

    # 2. Обробка звичайних текстових повідомлень
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, hello))

    #Обробка даних саме з початку date(.будь-який символ, *-декілька разів може повторюватись)
    app.add_handler(CallbackQueryHandler(date_button, pattern="^date_.*"))
    app.add_handler(CallbackQueryHandler(message_button, pattern="^message_.*"))

    print("Бот запущений...")
    app.run_polling()
