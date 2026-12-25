import os #this imports the module we interact with
import asyncio #allows asynchronous so no need to wait
from dotenv import load_dotenv #import fun from py so we can access thins in the .env
from telegram import Bot #imports the method we use to interact with telegram bot
load_dotenv()

TOKEN = os.getenv("BOT_TOKEN") #checking whether our token exists on env
if not TOKEN:
    raise ValueError("Bot token not found. Check your .env file.")

bot = Bot(token=TOKEN)

async def main():#checks if tg is busy
    bot_info= await bot.get_me()
    print(bot_info)

asyncio.run(main())