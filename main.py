import logging
import os
import re
from telegram import Update, ReplyKeyboardMarkup, InputMediaPhoto
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler
from sheets import get_profile_data, write_profile_data, get_city_sheet, write_suggestion
from datetime import datetime
from dotenv import load_dotenv
from pathlib import Path

PROFILE_BTN = "☕ Мне нужен профайл"
GRIND_BTN   = "⚙️ Я забыл как настроить помол"
WHEEL_BTN   = "🌯 Колесо вкусов"
OTHER_BTN   = "❗ Я всё равно ничего не понял"

CHOOSING_CITY, CHOOSING_ACTION, ASKING_ROAST_DATE, ASKING_FOR_NEW_PROFILE = range(4)

BASE_DIR = Path(__file__).resolve().parent
def img(path: str) -> Path:
    return BASE_DIR / path

FLAVOR_IMAGES = [
     "photo_2025-08-12_00-25-50.jpg",
     "photo_2025-08-12_00-23-28.jpg",
]
GRIND_IMAGE = "photo_2025-08-12_11-53-06.jpg"

FLAVOR_INSTRUCTION = (
    "Колесо вкусов кофе — это визуальное руководство, которое помогает определять и описывать различные дескрипторы, встречающиеся в кофе.\n"
    "Как читать это колесо:\n"
    "1) Начинай с центра → наружу.\n"
    "2) Сверяй свои ощущения с внешними секторами.\n"
    "Для удобства дескрипторы окрашены в разные цвета. Если не можешь сразу определить дескриптор, но возникает ассоциация, например, красного фрукта, нужно посмотреть на алый сектор и найти нужную."   
)

GRIND_INSTRUCTION = (
    "Как настроить помол:\n"
    "1) бубубу\n"
    "2) бебебе\n"
    "3)тут арина напишет\n"
    "4) и тут тоже арина напишет\n"
    "Повторяй, пока не попадёшь во время и вкус!"
)

TRAINER_BY_CITY = {
    "Киров":   "Если хочешь, можем настроить вместе. Пиши сюда: @oliyayy",
    "НН":      "Если хочешь, можем настроить вместе. Пиши сюда: @kotletnikovaa",
    "Владимир":"Если хочешь, можем настроить вместе. Пиши сюда: @ivanchik_l",
    "Саратов": "Если хочешь, можем настроить вместе. Пиши сюда: @suuuuumi",
    "Ижевск":  "Если хочешь, можем настроить вместе. Пиши сюда: @OffJeck",
}
DEFAULT_TRAINER = "Что-то пошло не так...Попробуй перезапустить бот!"

load_dotenv()  # загружает переменные из .env файла

BOT_TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

user_data = {}

if __name__ == '__main__':
    TOKEN = os.getenv("BOT_TOKEN") or "8453978658:AAFr07bBX-vfW8gF60TEq3MxeJc0gaFtOq8"

    app = Application.builder().token(BOT_TOKEN).build()

def esc(text: str) -> str:
    # чтобы спецсимволы в кнопках не ломали Regex
    return re.escape(text)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reply_keyboard = [["Киров", "НН"], ["Владимир", "Саратов"], ["Ижевск"]]
    await update.message.reply_text(
        "Привет, покоритель эспрессо! Сейчас я помогу тебе во всём разобраться, но для начала выбери свой город:",
        reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True)
    )
    return CHOOSING_CITY

async def city_chosen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    city = update.message.text.strip()
    user_data[update.effective_chat.id] = {"city": city}
    reply_keyboard = [["☕ Мне нужен профайл", "🌯 Колесо вкусов"],
                      ["⚙️ Я забыл как настроить помол", "❗ Я всё равно ничего не понял"]]
    await update.message.reply_text(
        f"Ты выбрал мой любимый город: {city}",
        reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True)
    )
    return CHOOSING_ACTION

async def ask_for_roast_date(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Введи дату обжарки в формате ДД.ММ.ГГГГ и я пороюсь в своей базе профайлов:")
    return ASKING_ROAST_DATE

async def handle_roast_date(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from datetime import datetime
    roast_date_input = update.message.text.strip()
    try:
        roast_date = datetime.strptime(roast_date_input, "%d.%m.%Y").strftime("%d.%m.%Y")
    except ValueError:
        await update.message.reply_text("Похоже ты ввел что-то не так🙁 Давай попробуем ещё разок, соблюдая формат ДД.ММ.ГГГГ:")
        return ASKING_ROAST_DATE
    chat_id = update.effective_chat.id
    city = user_data[chat_id]["city"]

    profile = get_profile_data(city, roast_date)
    if profile:
        text = (
            f"Нашёл для тебя пофайл!\n\n"
            f"Вход: {profile.get('Коридор Входа', '-')}\n"
            f"Выход: {profile.get('Коридор Выхода', '-')}\n"
            f"⏱ Время экстракции: {profile.get('Время экстракции', '-')}\n"
            f"🍫 Описание вкуса: {profile.get('Описание вкуса', '-')}\n"
            f"📌 Рекомендации: {profile.get('Рекомендации', '-')}\n"
            f"Помни, что с твоим оборудованием всё может быть по-другому, цифры выше это всего лишь ориентир! Успешного тебе покорения глубин эспрессо❤️"
        )
        await update.message.reply_text(text)
        return CHOOSING_ACTION
    else:
        await update.message.reply_text(
            "Такой даты обжарки ещё нет в базе, но ты можешь стать первооткрывателем!"
        "Если у тебя есть тайное знание,как вкусно выварить эту дату обжарки, ты можешь поделиться этим со мной. "
        "Напиши свой идеальный рецепт прямо сюда 👇.(да/нет)"
        )
        user_data[chat_id]["roast_date"] = roast_date
        return ASKING_FOR_NEW_PROFILE

async def handle_new_profile_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().lower()
    if text == "да":
        await update.message.reply_text("Отправь профайл в формате:\nВход,Выход, Время экстракции, Описание вкуса, Рекомендации")
        return ASKING_FOR_NEW_PROFILE
    else:
        await update.message.reply_text("Хорошо! Возвращаю тебя в главное меню. Просто напиши /start")
        return CHOOSING_ACTION

async def save_new_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = update.message.text.strip()
    chat_id = update.effective_chat.id
    user = update.effective_user
    city = user_data[chat_id]["city"]
    roast_date = user_data[chat_id]["roast_date"]
    # Подготовка данных для записи
    username = user.username or f"id_{user.id}"
    timestamp = datetime.now().strftime("%d.%m.%Y %H:%M")
    row = [timestamp, username, city, roast_date] + [x.strip() for x in data.split(",")]
    # Записываем
    write_suggestion(row)
    
    await update.message.reply_text(" Спасибо за твою отзывчивость, ты - настоящий профессионал! Мы записали твой профайл и скоро его проверим. Если хочешь выйти в главное меню, жми /start.")
    return CHOOSING_ACTION

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Хорошо! Возвращаю тебя в главное меню. Просто напиши /start")
    return CHOOSING_ACTION

async def ask_for_roast_date(update, context):
    await update.message.reply_text("Введи дату обжарки в формате ДД.ММ.ГГГГ:")
    return ASKING_ROAST_DATE

async def grind_handler(update, context):
    await update.message.reply_text("Инструкция по помолу…")
    return CHOOSING_ACTION  # или возврат в нужное состояние

async def flavor_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    files = [open(img(name), "rb") for name in FLAVOR_IMAGES]
    try:
        media = [InputMediaPhoto(f) for f in files]
        await context.bot.send_media_group(chat_id=chat_id, media=media)
    finally:
        for f in files:
            try:
                f.close()
            except Exception:
                pass

    reply_keyboard = [[PROFILE_BTN, WHEEL_BTN],
                      [GRIND_BTN, OTHER_BTN]]
    await update.message.reply_text(
        FLAVOR_INSTRUCTION,
        reply_markup=ReplyKeyboardMarkup(reply_keyboard, resize_keyboard=True)
    )
    # Остаёмся в состоянии выбора действия
    return CHOOSING_ACTION

async def other_handler(update, context):
    chat_id = update.effective_chat.id
    city = (
        context.user_data.get("city")
        or (user_data.get(update.effective_chat.id, {}).get("city") if "user_data" in globals() else None)
    )

    if not city:
        await update.message.reply_text("Сначала выбери, пожалуйста, город — нажми /start.")
        return CHOOSING_CITY

    trainer_msg = TRAINER_BY_CITY.get(city, DEFAULT_TRAINER)
    await update.message.reply_text(
        f"Бывает... Напиши тренеру, здесь тебе точно помогут!\n{trainer_msg}"
    )
    reply_keyboard = [[PROFILE_BTN, WHEEL_BTN],
                      [GRIND_BTN, OTHER_BTN]]
    await update.message.reply_text(
        "Как разберешься, можем начать заново!",
        reply_markup=ReplyKeyboardMarkup(reply_keyboard, resize_keyboard=True),
    )
    return CHOOSING_ACTION

async def grind_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    # фото + инструкция
    with open(img(GRIND_IMAGE), "rb") as f:
        await context.bot.send_photo(chat_id=chat_id, photo=f)
    await update.message.reply_text(GRIND_INSTRUCTION)

    # город-специфичное сообщение с тренером
    city = (
        context.user_data.get("city")
        or (user_data.get(chat_id, {}).get("city") if "user_data" in globals() else None)
    )
    if not city:
        # если город не выбран/потерялся — попросим выбрать заново
        await update.message.reply_text("Сначала выбери, пожалуйста, город — нажми /start.")
        return CHOOSING_CITY

    trainer_msg = TRAINER_BY_CITY.get(city, DEFAULT_TRAINER)
    await update.message.reply_text(trainer_msg)
    return CHOOSING_ACTION

global_menu_handlers = [
    # Нажали «профайл» в любой момент -> спрашиваем дату обжарки
    MessageHandler(filters.Regex(rf"^{esc(PROFILE_BTN)}$"), ask_for_roast_date),
    # Остальные кнопки — что у тебя уже есть
    MessageHandler(filters.Regex(rf"^{esc(GRIND_BTN)}$"), grind_handler),
    MessageHandler(filters.Regex(rf"^{esc(WHEEL_BTN)}$"), flavor_handler),
    MessageHandler(filters.TEXT & ~filters.COMMAND &
    filters.Regex(rf"^\s*{re.escape(OTHER_BTN)}\s*$"), other_handler),
]

conv_handler = ConversationHandler(
    entry_points=[
        CommandHandler("start", start), 
        CommandHandler("menu", start),   
    ],
    states = {
        CHOOSING_CITY: [
            *global_menu_handlers,
            MessageHandler(filters.TEXT & ~filters.COMMAND, city_chosen),
        ],
        CHOOSING_ACTION: [
            *global_menu_handlers,
            MessageHandler(filters.Regex(r"^профайл.*"), ask_for_roast_date),  
        ],
        ASKING_ROAST_DATE: [
            *global_menu_handlers,
            MessageHandler(filters.TEXT & ~filters.COMMAND, handle_roast_date),
        ],
        ASKING_FOR_NEW_PROFILE: [
            *global_menu_handlers,
            MessageHandler(filters.Regex(r"^(да|нет)$"), handle_new_profile_choice),
            MessageHandler(filters.TEXT & ~filters.COMMAND, save_new_profile),  
        ],
    },
    fallbacks=[
        CommandHandler("start", start),
        CommandHandler("cancel", cancel),
    ],
    allow_reentry=True,
)

app.add_handler(conv_handler)
app.run_polling()