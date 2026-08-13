# ⚡ TinderBolt v3 — AI Dating Assistant Telegram Bot

**TinderBolt v3** is an educational Telegram bot built with Python and OpenAI (ChatGPT), developed during a 5-day online marathon by JavaRush.  
The bot is designed to assist users in online dating: from profile optimization and generating openers to analyzing conversations, simulating dates, and offering relationship coaching.

---

## 🛠️ Features & Customization

The project is built on top of a starter framework provided by the marathon authors, utilizing helper functions like `send_text`, `send_photo`, and `send_text_buttons`.

### 💡 Custom Enhancements & Improvements:
* 🧠 **AI Relationship Coach (`/coach`)** — Added a custom, original feature designed to analyze complex communication scenarios, offer relationship advice, and review actions.
* ⚙️ **Refactored State Logic** — Fully refactored mode switching logic, replacing the basic `dialog.mode` approach with a more flexible and reliable state management using `context.user_data`.

---

## 🚀 Core Functionality (7 Commands)

* 🚀 **/start** — Main menu and bot initiation.
* ✨ **/profile** — Generation and optimization of profiles for dating apps (Tinder, Bumble, Badoo).
* 🧊 **/opener** — Generation of creative icebreakers to start conversations.
* 💬 **/message** — Conversation analysis and suggested replies.
* 🎭 **/date** — AI date simulator using roleplay interactions.
* 🧠 **/coach** — Personal AI relationship advisor and situation analyst (custom feature).
* ❓ **/gpt** — Free-form dialogue mode with ChatGPT.

---

## 🛠️ Tech Stack

* **Language:** Python 3.11+
* **Libraries:** `python-telegram-bot`, `python-dotenv`, `openai`
* **Learning Platform:** JavaRush 5-day Marathon

---

## **🚀 Getting Started**

1. **Clone the repository:**
   ```bash
   git clone https://github.com/AlinaFetisova/TinderBolt-v3.git
   cd TinderBolt-v3
   ``` 
   
2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux/macOS:
   source venv/bin/activate
   ``` 
   
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**  
   Create a `.env` file in the root directory and add your API keys:
   ```env
   BOT_TOKEN=your_telegram_bot_token
   OPENAI_TOKEN=your_openai_api_key
   ```

5. **Run the bot:**
   ```bash
   python bot.py
   ```
