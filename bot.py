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
import os #this imports the module we interact with
import json
import random
from dotenv import load_dotenv #import fun from py so we can access thins in the .env
from telegram import Update
from telegram.error import TelegramError
from telegram.ext import Application, CommandHandler, ContextTypes
#Application manages the bot's operations, including receiving updates, and handling incoming messages. 
#handler is something that listens for a particular event and executes a function when someone does /start /help....
#our program doesn't automatically know when someone is send message on the bot so it does polling- a continuous check for updates from tg

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN") #checking whether our token exists on env

if not TOKEN:
    raise ValueError("Bot token not found. Check your .env file.")


async def post_init(application):
    await application.bot.set_my_commands([
        ("start", "Welcome message"),
        ("help", "Show available commands"),
        ("join", "Join Secret Santa with your name"),
        ("leave", "Leave Secret Santa"),
        ("participants", "See who's participating"),
        ("draw", "Draw Secret Santa assignments"),
        ("assignments", "Organizer: See all assignments"),
        ("myassignment", "Check your recipient")
    ])


app = (
    Application.builder()
    .token(TOKEN)
    .post_init(post_init)
    .build()
)

#global datas
participants = {}
assignments = {}
started_users = set()
organizer_id = 1418160168

DATA_FILE = os.path.join(os.path.dirname(__file__), "data.json")

#save data to json
def save_data():
    data = {
        "participants": participants,
        "assignments": assignments,
        "started_users": list(started_users)
    }

    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)

#load saved data from json
def load_data():
    if not os.path.exists(DATA_FILE):
        return

    with open(DATA_FILE, "r") as file:
        data = json.load(file)

    participants.update({
        int(user_id): name
        for user_id, name in data.get("participants",{}).items()
    })

    assignments.update({
        int(giver): int(recipient)
        for giver, recipient in data.get("assignments",{}).items()
    })

    started_users.update(int(user_id) for user_id in data.get("started_users", []))


async def check_organizer(update: Update):
    user = update.effective_user

    if user.id != organizer_id or update.effective_chat.type != "private":
        await update.message.reply_text(
            "Sorry, this command is only available to the organizer in a private chat. 🎅"
        )
        return False

    return True


#the /start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type =="private":
        if update.effective_user.id not in started_users:
            started_users.add(update.effective_user.id)
            save_data()

    await update.message.reply_text(  
        "HO HO HO! Welcome to Secret Santa!🎅 \n"
        "Have you been naughty or nice this year? Santa's watching. 👀 \n"
        "Let's make some wallets suffer! 💸\n"
        "Use /help to see what i can do"
    )


#creating /help command

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Here's what you can do:\n\n"
        "/start - Welcome message\n"
        "/help - Show available commands\n"
        "/join Full Name - Join Secret Santa with your name\n"
        "/leave - Leave Secret Santa\n"
        "/participants - See who's participating \n"
        "/draw - Organizer only: Randomly assign recipients\n"
        "/assignments - Organizer only: See all assignments\n"
        "/myassignment - Check your Secret Santa recipient"
    )


#creating /join command
async def join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if assignments:
        await update.message.reply_text(
            "Santa has already made the matches! Registration is closed. 🎅"
        )
        return

    user = update.effective_user

    if user.id in participants:
        await update.message.reply_text(
            "You are already on the list! No need to get sneaky😏"
        )
        return

    if not context.args:
        await update.message.reply_text(
            "You need to enter your real name!\n"
            "Example: /join Abel Tesfaye"
        )
        return

    name = " ".join(context.args)

    participants[user.id] = name
    save_data()

    await update.message.reply_text(
        f"Welcome aboard, {name}!🎁 You're officially in!"
    )



#creating /leave command
async def leave(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if assignments:
        await update.message.reply_text(
            "Santa has already made the matches! You can't leave now. 🎅"
        )
        return

    user= update.effective_user

    if user.id not in participants:
        await update.message.reply_text(
            "You are already not on the list! your loss"
        )
        return

    name = participants[user.id]
    del participants[user.id]
    save_data()

    await update.message.reply_text(
        f"Bye bye, {name}! Santa won't visit you this year!"
    )



#creating /participants command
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



#creating /draw command
async def draw(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global assignments

    if not await check_organizer(update):
        return

    if assignments:
        await update.message.reply_text(
            "Santa has already made the matches! No cheating. 🎅"
        )
        return
    
    participant_ids= list(participants.keys())

    if len(participant_ids) < 2:
        await update.message.reply_text(
            "Bro, who are you gifting? Yourself? 😭 Go recruit some friends"
        )
        return
    
    not_started = [
        user_id for user_id in participant_ids
        if user_id not in started_users
    ]

    if not_started:
        missing_names = [
            participants[user_id] for user_id in not_started
        ]

        await update.message.reply_text(
            "These participants need to start me privately first:\n"
            + "\n".join(missing_names)
        )
        return
    
    #generating random assignments
    shuffled_ids= participant_ids.copy()
    random.shuffle(shuffled_ids)

    recipients = shuffled_ids[1:] + shuffled_ids[:1]
    assignments = dict(zip(shuffled_ids, recipients))
    save_data()
    
    #sending private messages
    failed_names = []

    for giver_id, recipient_id in assignments.items():
        recipient_name = participants[recipient_id]

        try:
            await context.bot.send_message(
                chat_id=giver_id,
                text=f"Your Secret Santa recipient is {recipient_name}! 🎁"
            )

        except TelegramError as error:
            print(f"Could not message {participants[giver_id]}: {error}")
            failed_names.append(participants[giver_id])


    if failed_names:
        await update.message.reply_text(
            "The draw is saved, but I couldn't send a private message to:\n"
            + "\n".join(failed_names)
            + "\nThey can open a private chat with me and use /myassignment."
        )

    else:
        await update.message.reply_text(
            "The Secret Santa draw is complete! 🎅"
        )


#creating /assignments command
async def show_assignments(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_organizer(update):
        return

    if not assignments:
        await update.message.reply_text(
            "The assignments haven't been drawn yet! 🎅"
        )
        return

    results = []

    for giver_id, recipient_id in assignments.items():
        giver_name = participants[giver_id]
        recipient_name = participants[recipient_id]

        results.append(f"{giver_name} → {recipient_name}")

    await update.message.reply_text(
        "🎄 Secret Santa Assignments:\n\n"
        + "\n".join(results)
    )


#creating /myassignment command
async def myassignment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if update.effective_chat.type != "private":
        await update.message.reply_text(
            "Check your assignment in our private chat! 🎅"
        )
        return

    if not assignments:
        await update.message.reply_text(
            "Santa hasn't made the assignments yet! Be patient. 🎅"
        )
        return

    if user.id not in assignments:
        await update.message.reply_text(
            "You're not part of this Secret Santa! 🎁"
        )
        return

    recipient_id = assignments[user.id]
    recipient_name = participants[recipient_id]

    await update.message.reply_text(
        f"Your Secret Santa recipient is {recipient_name}! 🎁"
        f"The budget is 400 - 1000 birr. GO CRAZY💸"
    )


load_data()


app.add_handler(CommandHandler("start",start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(CommandHandler("join", join))
app.add_handler(CommandHandler("leave", leave))
app.add_handler(CommandHandler("participants", show_participants))
app.add_handler(CommandHandler("draw",draw))
app.add_handler(CommandHandler("assignments", show_assignments))
app.add_handler(CommandHandler("myassignment", myassignment))

app.run_polling()