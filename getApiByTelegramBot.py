import json
import os
from telegram import Update
from telegram.ext import (Application, MessageHandler, CommandHandler, ContextTypes, filters)
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

async def callback_message(message):
    print(message)

class GetApiByTelegramBot:
    def __init__(self, token, callback):
        self.callback = callback
        self.token = token
        self.app = Application.builder().token(str(self.token)).build()

        # Register the message handler
        self.app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), self.handle_message))
        self.app.add_handler(MessageHandler(filters.Document.ALL | filters.PHOTO | filters.VIDEO | filters.AUDIO |
                                            filters.VOICE, self.handle_attachments))
        self.app.add_handler(CommandHandler("addgroup", self.addgroup))
        self.app.add_handler(CommandHandler("changeprompt", self.changeprompt))
        print("Bot starting......")
        print("Polling.......")
        self.app.run_polling(poll_interval=3)

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        result_string = {
            "message_id_group": update.message.chat.id,
            "message_name_group": str(update.message.chat.title),
            "user_id": update.message.from_user.id,
            "user_name": str(update.message.from_user.first_name + ' ' + update.message.from_user.last_name),
            "text": update.message.text,
            "message_time": str(update.message.date.astimezone().strftime("%d/%m/%Y %H:%M:%S"))
        }
        result_string = json.dumps(result_string, indent=4, ensure_ascii=False)
        await self.callback(result_string)

    async def addgroup(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        text = update.message.text
        text = text.replace("/addgroup", "").strip()
        text = text.split(",")
        if(len(text) == 4):
            result_string = {
                "id_root": int(text[0]),
                "name_root": str(text[1]),
                "id_forward": int(text[2]),
                "name_forward": str(text[3]),
            }

            result_string = json.dumps(result_string, indent=4, ensure_ascii=False)
            await self.callback(result_string)
        else:
            await update.message.reply_text("sai cu phap")

    async def changeprompt(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        text = update.message.text
        text = text.replace("/changeprompt", "").strip()
        text = text.split(",")
        if (len(text) == 2):
            result_string = {
                "system_prompt": str(text[0]),
                "user_prompt": str(text[1]),
            }
            result_string = json.dumps(result_string, indent=4, ensure_ascii=False)
            await self.callback(result_string)
        else:
            await update.message.reply_text("sai cu phap")

    async def handle_attachments(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        DOWNLOAD_DIR = "save_file_attachment"
        os.makedirs(DOWNLOAD_DIR, exist_ok=True)

        message = update.message
        file_id = None
        filename = None
        # Check attachment type
        if message.document:
            file_id = message.document.file_id
            filename = message.document.file_name or "document"
        elif message.photo:  # list of sizes, pick largest
            file_id = message.photo[-1].file_id
            filename = "photo.jpg"
        elif message.video:
            file_id = message.video.file_id
            filename = message.video.file_name or "video.mp4"
        elif message.audio:
            file_id = message.audio.file_id
            filename = message.audio.file_name or "audio.mp3"
        elif message.voice:
            file_id = message.voice.file_id
            filename = "voice.ogg"

        # Get file object from Telegram servers
        file = await context.bot.get_file(file_id)
        save_path = os.path.join(DOWNLOAD_DIR, filename)
        await self.callback(save_path)
        # Download file locally
        await file.download_to_drive(custom_path=save_path)
        await message.reply_text(f"File saved as {save_path}")

    def run(self):
        print("Bot starting......")
        print("Polling.......")
        self.app.run_polling(poll_interval=3)

if __name__ == '__main__':
    TOKEN = "8293806071:AAG8ACfZ4moszvovM7WmaShb3fiwR_ZVXhk"
    bot = GetApiByTelegramBot(TOKEN, callback_message)

