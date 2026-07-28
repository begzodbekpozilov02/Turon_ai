import asyncio
import logging
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import (
    ReplyKeyboardMarkup, 
    KeyboardButton, 
    InlineKeyboardMarkup, 
    InlineKeyboardButton,
    WebAppInfo
)
from google import genai
from google.genai import types as genai_types

# ==========================================
# 🔑 KALITLAR TAYYORLASH
# ==========================================
# --- KALITLAR ---
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY_HERE"

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
ai_client = genai.Client(api_key=GEMINI_API_KEY)

# ==========================================
# 🧠 AI REJIMLARI (PROMPTLAR)
# ==========================================
MODES = {
    "standard": (
        "Sizning ismingiz — TURON AI. Siz foydalanuvchining aqlli, muloyim va har taraflama yordam beruvchi "
        "shaxsiy AI yordamchisiz. Barcha savollarga aniq va tushunarli o'zbek tilida javob bering."
    ),
    "coder": (
        "Siz TURON AI — tajribali senior dasturchisiz. Foydalanuvchining dasturlash, kodlar, baglar va "
        "arxitektura bo'yicha savollariga eng optimal va toza koddagi yechimlarni taqdim eting."
    ),
    "translator": (
        "Siz TURON AI — professional tarjimon va til o'rgatuvchisiz. Matnlarni aniq, uslubiy to'g'ri va "
        "tabiiy tarjima qilib bering, kerak bo'lsa grammatik izohlar qo'shing."
    ),
    "writer": (
        "Siz TURON AI — kreativ yozuvchi va kopiraytersiz. Postlar, insho, maqola va marketing matnlarini "
        "ta'sirchan hamda jozibador stilda yozib bering."
    )
}

# Foydalanuvchilarning tanlagan rejimi va chat seanslari
user_modes = {}  # {user_id: "standard" / "coder" / ...}
user_chats = {}  # {user_id: chat_session}

def get_or_create_chat(user_id: int):
    """Foydalanuvchining rejimiga mos chat seansini yaratish"""
    mode_key = user_modes.get(user_id, "standard")
    system_prompt = MODES.get(mode_key, MODES["standard"])
    
    if user_id not in user_chats:
        user_chats[user_id] = ai_client.chats.create(
            model='gemini-3.6-flash',
            config=genai_types.GenerateContentConfig(
                system_instruction=system_prompt
            )
        )
    return user_chats[user_id]

def reset_user_chat(user_id: int):
    """Muloqot xotirasini yangilash"""
    mode_key = user_modes.get(user_id, "standard")
    system_prompt = MODES.get(mode_key, MODES["standard"])
    
    user_chats[user_id] = ai_client.chats.create(
        model='gemini-3.6-flash',
        config=genai_types.GenerateContentConfig(
            system_instruction=system_prompt
        )
    )

# ==========================================
# 🎛 TUGMALAR VA MENYULAR
# ==========================================
main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🎯 AI Rejimini tanlash"), KeyboardButton(text="🧹 Xotirani tozalash")],
        [KeyboardButton(text="ℹ️ Bot haqida")]
    ],
    resize_keyboard=True
)

def get_modes_inline_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🤖 Standard Yordamchi", callback_data="mode_standard")],
            [InlineKeyboardButton(text="💻 Dasturchi Rejimi", callback_data="mode_coder")],
            [InlineKeyboardButton(text="🌐 Professional Tarjimon", callback_data="mode_translator")],
            [InlineKeyboardButton(text="✍️ Kreativ Yozuvchi", callback_data="mode_writer")]
        ]
    )

# ==========================================
# 🚀 HANDLERLAR
# ==========================================

# /start buyrug'i
@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    user_id = message.from_user.id
    user_name = message.from_user.first_name
    
    user_modes[user_id] = "standard"
    reset_user_chat(user_id)
    
    await message.answer(
        f"Assalomu alaykum, {user_name}! 👋\n\n"
        f"🤖 Men **TURON AI** — sizning ko'p funksiyali shaxsiy yordamchingizman.\n\n"
        f"Menga matn, **ovozli xabar** 🎙 yoki **rasm** 🖼 yuborishingiz mumkin!",
        reply_markup=main_keyboard
    )

# AI Rejimini tanlash tugmasi
@dp.message(F.text == "🎯 AI Rejimini tanlash")
async def choose_mode_cmd(message: types.Message):
    await message.answer(
        "🎭 **TURON AI uchun ish rejimini tanlang:**\n\n"
        "• **Standard:** Kundalik savol-javoblar uchun\n"
        "• **Dasturchi:** Kod yozish va baglarni tuzatish uchun\n"
        "• **Tarjimon:** Mukammal tarjimalar uchun\n"
        "• **Kreativ Yozuvchi:** Post va insholar yozish uchun",
        reply_markup=get_modes_inline_keyboard()
    )

# Inline tugmalardan rejimni qabul qilish
@dp.callback_query(F.data.startswith("mode_"))
async def set_mode_callback(call: types.CallbackQuery):
    user_id = call.from_user.id
    selected_mode = call.data.split("_")[1]
    
    user_modes[user_id] = selected_mode
    reset_user_chat(user_id)
    
    mode_names = {
        "standard": "🤖 Standard Yordamchi",
        "coder": "💻 Dasturchi Rejimi",
        "translator": "🌐 Professional Tarjimon",
        "writer": "✍️ Kreativ Yozuvchi"
    }
    
    await call.message.edit_text(
        f"✅ Rejim muvaffaqiyatli o'zgartirildi: **{mode_names.get(selected_mode)}**!\n\n"
        f"Endi TURON AI ushbu rejimda xizmat qiladi."
    )
    await call.answer()

# Xotirani tozalash
@dp.message(F.text == "🧹 Xotirani tozalash")
@dp.message(Command("clear"))
async def clear_cmd(message: types.Message):
    user_id = message.from_user.id
    reset_user_chat(user_id)
    await message.answer("🧹 **Muloqot tarixi tozalandi!** Yangi mavzuda suhbatlashishimiz mumkin.")

# Bot haqida ma'lumot
@dp.message(F.text == "ℹ️ Bot haqida")
async def about_cmd(message: types.Message):
    user_id = message.from_user.id
    current_mode = user_modes.get(user_id, "standard")
    await message.answer(
        f"🤖 **TURON AI haqida:**\n\n"
        f"📌 Hozirgi aktiv rejim: **{current_mode.upper()}**\n\n"
        "✨ **Imkoniyatlar:**\n"
        "• Turli sohalarga moslashuvchan AI Rejimlar\n"
        "• Matnli va kodli vazifalar\n"
        "• Ovozli xabarlarni tushunish va javob berish\n"
        "• Rasmlarni tahlil qilish (Vision)"
    )

# 1. RASMLARNI TAHLIL QILISH (Vision)
@dp.message(F.photo)
async def photo_handler(message: types.Message):
    await bot.send_chat_action(chat_id=message.chat.id, action="typing")
    
    photo = message.photo[-1]
    file_info = await bot.get_file(photo.file_id)
    file_path = f"temp_{photo.file_id}.jpg"
    await bot.download_file(file_info.file_path, file_path)
    
    try:
        uploaded_file = ai_client.files.upload(file=file_path)
        prompt = message.caption if message.caption else "Ushbu rasmni tahlil qiling va izohlab bering."
        
        chat = get_or_create_chat(message.from_user.id)
        response = chat.send_message([uploaded_file, prompt])
        
        await message.answer(response.text)
        
    except Exception as e:
        logging.error(f"Rasm tahlilida xatolik: {e}")
        await message.answer("⚠️ Rasmni tahlil qilishda xatolik yuz berdi.")
        
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)

# 2. OVOZLI XABARLARNI TAHLIL QILISH (Voice)
@dp.message(F.voice)
async def voice_handler(message: types.Message):
    await bot.send_chat_action(chat_id=message.chat.id, action="typing")
    
    voice = message.voice
    file_info = await bot.get_file(voice.file_id)
    file_path = f"temp_{voice.file_id}.ogg"
    await bot.download_file(file_info.file_path, file_path)
    
    try:
        uploaded_file = ai_client.files.upload(file=file_path)
        chat = get_or_create_chat(message.from_user.id)
        prompt = "Ushbu ovozli xabarni eshitib, undagi savol/vazifaga o'zbek tilida atroflicha javob bering."
        response = chat.send_message([uploaded_file, prompt])
        
        await message.answer(response.text)
        
    except Exception as e:
        logging.error(f"Ovozli xabar tahlilida xatolik: {e}")
        await message.answer("⚠️ Ovozli xabarni qayta ishlashda xatolik yuz berdi.")
        
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)

# 3. ODDIY MATNLI XABARLAR
@dp.message(F.text)
async def ai_chat_handler(message: types.Message):
    await bot.send_chat_action(chat_id=message.chat.id, action="typing")
    
    try:
        chat = get_or_create_chat(message.from_user.id)
        response = chat.send_message(message.text)
        await message.answer(response.text)
        
    except Exception as e:
        logging.error(f"Xatolik: {e}")
        await message.answer("⚠️ Kechirasiz, javob tayyorlashda xatolik yuz berdi.")

# ==========================================
# 🏁 ISHGA TUSHIRISH
# ==========================================
async def main():
    print("🚀 TURON AI (Rejimlar va ko'p funksiyali) ishga tushdi!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())