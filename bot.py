"""import os #this imports the module we interact with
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
"""
import os
import random
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
#Application manages the bot's operations, including receiving updates and handling incoming messages. 
#handler is something that listens for a particular event and executes a function when that event occurs. aka when somebody does /start /help....
#our program doesn't automatically know when someone is send message on the bot so it does polling- a continuous check for updates from tg

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise ValueError("Bot token not found. Check your .env file.")

app = Application.builder().token(TOKEN).build() #basically the app is being accessed then configured then bot token authentication the built as object and stored in app


#the /start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "HO HO HO! Welcome to Secret Santa!🎅 \n"
        "Have you been naughty or nice this year? Santa's watching. 👀 \n"
        "Let's make some wallets suffer! 💸\n"
        "Use /help to see what i can do"
    )
#creating apk

participants = {}
assignments = {}

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
          "Here's what you can do:\n\n"
        "/start - Welcome message\n"
        "/help - Show available commands\n"
        "/join - Join Secret Santa\n"
        "/leave - Leave Secret Santa\n"
        "/participants - See who's participating \n"
        "/draw - Randomly assign Secret Santa recipients"
    )


async def join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user= update.effective_user

    if user.id in participants:
        await update.message.reply_text(
            "You are already on the list! No need to get sneaky😏"
        )
        return
    
    participants[user.id]= user.first_name
    await update.message.reply_text(
        f"Welcome aboard, {user.first_name}!🎁 You're officially in!"
    )

async def leave(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user= update.effective_user

    if user.id not in participants:
        await update.message.reply_text(
            "You are already not on the list! your loss"
        )
        return
    del participants[user.id]
    await update.message.reply_text(
        f"Bye bye, {user.first_name}! Santa won't visit you this year!"
    )


async def show_participants(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if not participants:
        await update.message.reply_text(
            "Nobody has joined yet. Be the first "
        )
        return
  
    names = "\n".join(participants.values())
    await update.message.reply_text(
        f"Our Secret Santa🎅 participants:\n {names}"
    )




async def draw(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global assignments

    if assignments:
        await update.message.reply_text(
            "Santa has already made the matches! No cheating. 🎅"
        )
        return
    
    participant_ids= list(participants.keys())

    if len(participant_ids) < 2:
        await update.message.reply_text(
            "Bro, who are you gifting? Yourself? 😭 Go recruit some friends" )
        return
    
    shuffled_ids= participant_ids.copy()
    random.shuffle(shuffled_ids)
    
    while not all(
        giver != recipient
        for giver, recipient in zip(participant_ids, shuffled_ids)
        ):
            random.shuffle(shuffled_ids)
       
    assignments = dict(zip(participant_ids, shuffled_ids))

    await update.message.reply_text(
        "The Secret Santa draw is complete! 🎅"
    )


app.add_handler(CommandHandler("start",start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(CommandHandler("join", join))
app.add_handler(CommandHandler("leave", leave))
app.add_handler(CommandHandler("participants", show_participants))
app.add_handler(CommandHandler("draw",draw))

app.run_polling()







   


