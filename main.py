import asyncio
import logging
import os
import uuid
from pathlib import Path

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.types import FSInputFile
from dotenv import load_dotenv

from my_converter import audio_to_midi, midi_to_image

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

DOWNLOAD_PATH = Path("voice_messages")
DOWNLOAD_PATH.mkdir(exist_ok=True)

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(name)s - %(message)s")
logger = logging.getLogger(__name__)

bot = Bot(token=TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer("👋 Привіт! Надішли аудіо, а я зроблю з нього ноти.")

@dp.message(F.content_type.in_({'voice', 'audio'}))
async def handle_audio(message: types.Message):
    await bot.send_chat_action(chat_id=message.chat.id, action="upload_document")
    status_msg = await message.reply("📥 Завантажую аудіо...")

    random_name = str(uuid.uuid4())[:8] 
    
    if message.voice:
        file_id = message.voice.file_id
        ext = "ogg"
    else:
        file_id = message.audio.file_id
        ext = "mp3"

    file_name = f"{random_name}.{ext}"
    input_file_path = DOWNLOAD_PATH / file_name
    
    midi_path = None
    image_path = None

    try:
        file = await bot.get_file(file_id)
        await bot.download_file(file.file_path, input_file_path)
        
        await status_msg.edit_text("🤖 Слухаю... (AI думає)")
        
        loop = asyncio.get_running_loop()
        midi_path = await loop.run_in_executor(None, audio_to_midi, input_file_path)

        if not midi_path or not midi_path.exists():
            await status_msg.edit_text("❌ AI не почув нот.")
            return

        await status_msg.edit_text("🎨 Малюю ноти (MuseScore)...")
        
        image_path = await loop.run_in_executor(None, midi_to_image, midi_path)

        await status_msg.delete()
        
        if image_path and image_path.exists():
            await message.answer_photo(FSInputFile(image_path), caption="🎼 **Твій результат!**")
        else:
            await message.answer("⚠️ Картинка не вийшла, але ось MIDI:")

        clean_midi_path = midi_path.with_name(f"{midi_path.stem}_clean.mid")
        
        if clean_midi_path.exists():
            file_to_send = FSInputFile(clean_midi_path)
            caption_text = "🎹 MIDI файл (Melody Only - Очищений)"
            midi_path_to_delete = clean_midi_path 
        else:
            file_to_send = FSInputFile(midi_path)
            caption_text = "🎹 MIDI файл (Сирий)"
            midi_path_to_delete = None

        await message.answer_document(file_to_send, caption=caption_text)
        
        if midi_path_to_delete and midi_path_to_delete.exists():
             midi_path_to_delete.unlink()

    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        await message.answer(f"❌ Помилка: {e}")

    finally:
        for p in [input_file_path, midi_path, image_path]:
            if p and p.exists():
                try:
                    p.unlink()
                except:
                    pass
        logger.info("🧹 Cleaned up.")

async def main():
    logger.info("Bot started!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())