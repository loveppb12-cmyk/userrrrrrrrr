import asyncio
import random
import logging
from datetime import datetime
from pyrogram import Client, filters
from pyrogram.errors import FloodWait, ChatWriteForbidden, UserNotParticipant
import os

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Configuration from environment variables
API_ID = int(os.environ.get("20284828", 0))
API_HASH = os.environ.get("a980ba25306901d5c9b899414d6a9ab7", "")
SESSION_STRING = os.environ.get("AQE1hZwAFc7JNzZBOwwhUO6MWML35xlNBBES-0YJ3Ah5NA9RXlRezeN0Ipgvw4zEnnupz_f0sDZRY1GZjlMLch2gy5YwrQe_8l5haz15Ghkr1E-LghXneVRwfYJtFMIZRlaPKJmzRHAPBOiNTqNeEM5cg1AuGjWYfAALfUjblGUcuUEbteCjOdyjdtFptwQqR6Shyi00MPdbECJlctLjhAywhfF9ztZ9eEbEPbFO-W_-1uGvipAOIrPfh5V92fU_w9svvKaYYgaanzUNafaTI_V37x0N3EN0UPpP4xyZeucuYuu-zj1aX-8nhzl7tq5s93G1NR5KfDtqp6XP8pPRTpgnbguBrgAAAAHZ-gCkAA", "")

# Random messages
MESSAGES = [
    "hi", "hello", "hru", "mumbai boy?", "delhi boy?", 
    "i am", "i am alone", "help", "need", "dost",
    "what's up?", "how's everyone?", "good morning",
    "good evening", "anyone online?", "chilling",
    "bored", "let's chat", "nice day", "weather is good"
]

# Initialize Pyrogram client with session string
app = Client(
    "my_userbot",
    api_id=API_ID,
    api_hash=API_HASH,
    session_string=SESSION_STRING
)

# Store to avoid immediate repeats
last_messages = {}

async def send_random_message(chat_id):
    """Send random message to a group"""
    try:
        # Get previous message for this chat
        previous = last_messages.get(chat_id)
        
        # Select random message (avoid repeating same message)
        available_messages = [m for m in MESSAGES if m != previous]
        if not available_messages:
            available_messages = MESSAGES
            
        message = random.choice(available_messages)
        last_messages[chat_id] = message
        
        # Send message
        await app.send_message(chat_id=chat_id, text=message)
        logger.info(f"✅ Sent to chat {chat_id}: {message}")
        
        return True
        
    except FloodWait as e:
        logger.warning(f"⏳ Flood wait: {e.value} seconds")
        await asyncio.sleep(e.value)
        return False
    except ChatWriteForbidden:
        logger.warning(f"🚫 No permission in chat {chat_id}")
        return False
    except Exception as e:
        logger.error(f"❌ Error in chat {chat_id}: {str(e)}")
        return False

async def message_loop():
    """Main loop to send messages"""
    logger.info("🚀 Userbot started!")
    
    # Get user info
    me = await app.get_me()
    logger.info(f"👤 Logged in as: {me.first_name} (@{me.username})")
    
    while True:
        try:
            # Get all groups
            groups = []
            async for dialog in app.get_dialogs():
                if dialog.chat.type in ["group", "supergroup"]:
                    groups.append(dialog.chat.id)
            
            if groups:
                logger.info(f"📊 Found {len(groups)} groups")
                
                # Send to each group
                for i, chat_id in enumerate(groups, 1):
                    success = await send_random_message(chat_id)
                    
                    # Delay between groups (2-5 seconds)
                    if i < len(groups):
                        await asyncio.sleep(random.uniform(2, 5))
            
            # Wait for next cycle
            wait_time = 60  # 1 minute
            logger.info(f"⏰ Next cycle in {wait_time} seconds...")
            await asyncio.sleep(wait_time)
            
        except Exception as e:
            logger.error(f"🔥 Main loop error: {str(e)}")
            await asyncio.sleep(30)

@app.on_message(filters.command("start") & filters.private)
async def start_command(client, message):
    await message.reply_text(
        "🤖 **Userbot Active**\n"
        f"📝 Messages pool: {len(MESSAGES)}\n"
        "⏱️  Interval: 60 seconds\n"
        "Use /status to check groups"
    )

@app.on_message(filters.command("status") & filters.private)
async def status_command(client, message):
    groups = []
    async for dialog in app.get_dialogs():
        if dialog.chat.type in ["group", "supergroup"]:
            groups.append(dialog.chat.title)
    
    await message.reply_text(
        f"📊 **Status Report**\n"
        f"• Active: ✅\n"
        f"• Groups: {len(groups)}\n"
        f"• Last cycle: {datetime.now().strftime('%H:%M:%S')}"
    )

async def main():
    await app.start()
    await message_loop()

if __name__ == "__main__":
    asyncio.run(main())
