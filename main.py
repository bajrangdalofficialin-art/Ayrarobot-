import os
import logging
import asyncio
from datetime import timedelta, datetime
from random import choice
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, filters,
    ContextTypes, ChatMemberHandler
)
from telegram.constants import ParseMode
from telegram.error import TelegramError

# Load environment variables
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
YOUTUBE_URL = "https://youtube.com/@team.vortexx?si=WW5teubSIKlFBfLW"
CHANNEL_URL = "https://t.me/VORTEXXCLAN"

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Store all group chat IDs where the bot is present
group_ids = set()

# Friendly messages (emoji included)
FRIENDLY_MESSAGES = [
    "Hello everyone! Hope you're all having a great day! 🌸",
    "Hey guys! What's up? 🎀",
    "Hiya! Just dropping by to say hello 👋",
    "Good morning/afternoon/evening everyone! ☀️",
    "Remember to be kind to each other! 💖",
    "Spreading some love and good vibes ✨",
    "Hello from Ayra! How's everyone doing today? 🥰",
]

# -----------------------------------------------------------------------------
# Helper functions
# -----------------------------------------------------------------------------
async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Check if the user who issued the command is an admin or creator."""
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    member = await context.bot.get_chat_member(chat_id, user_id)
    return member.status in ["administrator", "creator"]

def get_welcome_message(user):
    """Return welcome text with mention or username."""
    if user.username:
        return f"Welcome to basement @{user.username} 🎀"
    else:
        return f"Welcome to basement {user.first_name} 🎀"

def get_welcome_buttons():
    """Return inline keyboard with two URL buttons side by side."""
    keyboard = [
        [
            InlineKeyboardButton("📺 YouTube", url=YOUTUBE_URL),
            InlineKeyboardButton("📢 Main Channel", url=CHANNEL_URL),
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

# -----------------------------------------------------------------------------
# Handlers
# -----------------------------------------------------------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a message when the command /start is issued."""
    await update.message.reply_text(
        "Hi! I'm Ayra, your friendly group manager. Use /help to see what I can do."
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a list of commands."""
    commands = """
/help - Show this message
/id - Get your user ID and chat ID

*Admin commands* (group admins only):
/ban [user_id] - Ban a user (reply to their message to ban)
/unban [user_id] - Unban a user
/mute [user_id] - Mute a user (reply to their message)
/unmute [user_id] - Unmute a user
/timeout <minutes> - Timeout a user for X minutes (reply to their message)
/pin - Pin the replied message
/unpin - Unpin the replied message (or latest pinned)
/del - Delete the replied message
/purge <N> - Delete last N messages (use carefully)
    """
    await update.message.reply_text(commands, parse_mode=ParseMode.MARKDOWN)

async def id_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Return user id and chat id."""
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    await update.message.reply_text(f"Your ID: `{user_id}`\nChat ID: `{chat_id}`", parse_mode=ParseMode.MARKDOWN)

# -----------------------------------------------------------------------------
# Admin commands
# -----------------------------------------------------------------------------
async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    try:
        args = context.args
        chat_id = update.effective_chat.id
        if update.message.reply_to_message:
            user_id = update.message.reply_to_message.from_user.id
        elif args:
            user_id = int(args[0])
        else:
            await update.message.reply_text("Reply to a user or provide user_id.")
            return
        await context.bot.ban_chat_member(chat_id, user_id)
        await update.message.reply_text(f"✅ User {user_id} has been banned.")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

async def unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    try:
        args = context.args
        chat_id = update.effective_chat.id
        if update.message.reply_to_message:
            user_id = update.message.reply_to_message.from_user.id
        elif args:
            user_id = int(args[0])
        else:
            await update.message.reply_text("Reply to a user or provide user_id.")
            return
        await context.bot.unban_chat_member(chat_id, user_id)
        await update.message.reply_text(f"✅ User {user_id} has been unbanned.")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

async def mute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    try:
        chat_id = update.effective_chat.id
        if update.message.reply_to_message:
            user_id = update.message.reply_to_message.from_user.id
        else:
            await update.message.reply_text("Reply to a user to mute them.")
            return
        # Restrict: cannot send messages
        permissions = {"can_send_messages": False}
        await context.bot.restrict_chat_member(chat_id, user_id, permissions)
        await update.message.reply_text(f"✅ User {user_id} has been muted.")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

async def unmute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    try:
        chat_id = update.effective_chat.id
        if update.message.reply_to_message:
            user_id = update.message.reply_to_message.from_user.id
        else:
            await update.message.reply_text("Reply to a user to unmute them.")
            return
        # Restore full permissions (let them send all)
        permissions = {
            "can_send_messages": True,
            "can_send_media_messages": True,
            "can_send_polls": True,
            "can_send_other_messages": True,
            "can_add_web_page_previews": True,
            "can_change_info": False,
            "can_invite_users": False,
            "can_pin_messages": False,
        }
        await context.bot.restrict_chat_member(chat_id, user_id, permissions)
        await update.message.reply_text(f"✅ User {user_id} has been unmuted.")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

async def timeout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mute a user for a given number of minutes."""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    try:
        args = context.args
        if not args or not args[0].isdigit():
            await update.message.reply_text("Usage: /timeout <minutes> (reply to a user)")
            return
        minutes = int(args[0])
        chat_id = update.effective_chat.id
        if update.message.reply_to_message:
            user_id = update.message.reply_to_message.from_user.id
        else:
            await update.message.reply_text("Reply to a user to timeout them.")
            return
        until_date = datetime.now() + timedelta(minutes=minutes)
        permissions = {"can_send_messages": False}
        await context.bot.restrict_chat_member(chat_id, user_id, permissions, until_date=until_date)
        await update.message.reply_text(f"✅ User {user_id} has been timed out for {minutes} minutes.")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

async def pin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    if not update.message.reply_to_message:
        await update.message.reply_text("Reply to a message to pin it.")
        return
    try:
        await context.bot.pin_chat_message(update.effective_chat.id, update.message.reply_to_message.message_id)
        await update.message.reply_text("📌 Message pinned.")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

async def unpin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    try:
        if update.message.reply_to_message:
            await context.bot.unpin_chat_message(update.effective_chat.id, update.message.reply_to_message.message_id)
            await update.message.reply_text("📌 Message unpinned.")
        else:
            await context.bot.unpin_chat_message(update.effective_chat.id)
            await update.message.reply_text("📌 Latest pinned message unpinned.")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

async def delete_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Delete the replied message (admin only)."""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    if not update.message.reply_to_message:
        await update.message.reply_text("Reply to a message to delete it.")
        return
    try:
        await context.bot.delete_message(update.effective_chat.id, update.message.reply_to_message.message_id)
        # Also delete the command message for cleanliness
        await context.bot.delete_message(update.effective_chat.id, update.message.message_id)
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

async def purge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Delete last N messages (admin only)."""
    if not await is_admin(update, context):
        await update.message.reply_text("❌ You need to be an admin to use this command.")
        return
    args = context.args
    if not args or not args[0].isdigit():
        await update.message.reply_text("Usage: /purge <number>")
        return
    count = int(args[0])
    if count < 1 or count > 100:
        await update.message.reply_text("Please provide a number between 1 and 100.")
        return
    chat_id = update.effective_chat.id
    message_id = update.message.message_id
    try:
        # Delete the command message first
        await context.bot.delete_message(chat_id, message_id)
        # Delete previous messages (we need message ids, we can fetch recent messages? Not directly.
        # Alternative: iterate downwards from command message id
        deleted = 0
        for msg_id in range(message_id - 1, message_id - count - 1, -1):
            try:
                await context.bot.delete_message(chat_id, msg_id)
                deleted += 1
                await asyncio.sleep(0.5)  # avoid flood limits
            except:
                pass
        await context.bot.send_message(chat_id, f"✅ Deleted {deleted} messages.")
    except Exception as e:
        await context.bot.send_message(chat_id, f"Error during purge: {e}")

# -----------------------------------------------------------------------------
# New member welcome
# -----------------------------------------------------------------------------
async def welcome_new_members(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send welcome message when new users join."""
    for member in update.message.new_chat_members:
        if member.id == context.bot.id:
            # Bot itself joined – add group to set
            group_ids.add(update.effective_chat.id)
            await update.message.reply_text("Thanks for adding me! Use /help to see my commands.")
        else:
            # New human member
            welcome_text = get_welcome_message(member)
            keyboard = get_welcome_buttons()
            await update.message.reply_text(welcome_text, reply_markup=keyboard)

# -----------------------------------------------------------------------------
# Track group membership
# -----------------------------------------------------------------------------
async def track_chats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Update group_ids set when bot is added/removed from groups."""
    result = update.my_chat_member
    if result.chat.type in ["group", "supergroup"]:
        chat_id = result.chat.id
        # If new status is member/administrator, add; if left/kicked, remove
        new_status = result.new_chat_member.status
        if new_status in ["member", "administrator"]:
            group_ids.add(chat_id)
            logger.info(f"Added to group {chat_id}")
        else:
            group_ids.discard(chat_id)
            logger.info(f"Removed from group {chat_id}")

# Also add group on any incoming message (fallback)
async def track_from_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type in ["group", "supergroup"]:
        group_ids.add(update.effective_chat.id)

# -----------------------------------------------------------------------------
# Periodic friendly message
# -----------------------------------------------------------------------------
async def send_friendly_message(context: ContextTypes.DEFAULT_TYPE):
    """Send a random friendly message to every group the bot is in."""
    message = choice(FRIENDLY_MESSAGES)
    for chat_id in group_ids:
        try:
            await context.bot.send_message(chat_id, message)
        except TelegramError as e:
            logger.error(f"Failed to send to {chat_id}: {e}")

# -----------------------------------------------------------------------------
# Error handler
# -----------------------------------------------------------------------------
async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.error(msg="Exception while handling an update:", exc_info=context.error)

# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------
def main():
    """Start the bot."""
    # Create the Application
    application = Application.builder().token(BOT_TOKEN).build()

    # Command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("id", id_command))

    # Admin commands
    application.add_handler(CommandHandler("ban", ban))
    application.add_handler(CommandHandler("unban", unban))
    application.add_handler(CommandHandler("mute", mute))
    application.add_handler(CommandHandler("unmute", unmute))
    application.add_handler(CommandHandler("timeout", timeout))
    application.add_handler(CommandHandler("pin", pin))
    application.add_handler(CommandHandler("unpin", unpin))
    application.add_handler(CommandHandler("del", delete_message))
    application.add_handler(CommandHandler("purge", purge))

    # Welcome new members
    application.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_new_members))

    # Track group membership
    application.add_handler(ChatMemberHandler(track_chats, ChatMemberHandler.MY_CHAT_MEMBER))
    application.add_handler(MessageHandler(filters.ALL, track_from_message), group=-1)  # low priority

    # Periodic friendly message every 2 hours
    job_queue = application.job_queue
    job_queue.run_repeating(send_friendly_message, interval=timedelta(hours=2), first=10)

    # Error handler
    application.add_error_handler(error_handler)

    # Start polling
    logger.info("Bot is starting...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
