# Load environment
import os
from dotenv import load_dotenv

load_dotenv()  # Looks for .env in current directory

# Fetch environment variables
openai_api = os.getenv("OPENAI_API_KEY")
telegram_api = os.getenv("TELEGRAM_API_KEY")

# Optional: Set them globally for libraries like openai/aiogram
os.environ["OPENAI_API_KEY"] = openai_api or ""
os.environ["TELEGRAM_API_KEY"] = telegram_api or ""

# Test the values (just show if loaded, hide actual key)
print("✅ OpenAI Key:", openai_api[:8] + "..." if openai_api else "❌ Not Found")
print("✅ Telegram Key:", telegram_api[:8] + "..." if telegram_api else "❌ Not Found")


import asyncio
import os
import logging
import sys
import nest_asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message
import openai


# Patch event loop for Jupyter
nest_asyncio.apply()

# Initialize dispatcher
dp = Dispatcher()

# Conversation memory
class GPTContext:
    def __init__(self):
        self.history = []

    def add_user_message(self, text):
        self.history.append({"role": "user", "content": text})

    def add_bot_response(self, text):
        self.history.append({"role": "assistant", "content": text})

    def clear(self):
        self.history = []

    def get_history(self):
        return self.history

context = GPTContext()

# /start command
@dp.message(Command('start'))
async def command_start_handler(message: Message):
    await message.reply("👋 Hey there! I'm your AI chat buddy powered by GPT.\nCreated with love by Harshit 💻")

# /help command
@dp.message(Command("help"))
async def command_help_handler(message: Message):
    help_text = """🛠 Available Commands:
/start - Begin our chat journey
/help - Show this help message
/clear - Forget previous messages (reset context)
Just type anything else and I'll try my best to respond!"""
    await message.reply(help_text)

# /clear command
@dp.message(Command("clear"))
async def command_clear_handler(message: Message):
    context.clear()
    await message.reply("✅ Memory cleared. We’re starting fresh!")

# Respond to normal messages
@dp.message()
async def repeat(message: Message):
    try:
        context.add_user_message(message.text)
        response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=context.get_history()
        )
        reply_text = response.choices[0].message.content
        context.add_bot_response(reply_text)
        await message.reply(reply_text)
    except Exception as e:
        await message.reply(f"⚠️ Oops! Something went wrong:\n{str(e)}")

# Run the bot
async def main():
    bot = Bot(token=os.environ['TELEGRAM_API_KEY'])
    await dp.start_polling(bot)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())
