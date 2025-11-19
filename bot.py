import logging
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# 🔑 ВСТАВЬ СЮДА СВОЙ ТОКЕН
BOT_TOKEN = "8445637513:AAHTAFSMg7xWYED21g_CdL1J2ajTOdHh9G4"

# 🔔 Твой Telegram ID, чтобы бот слал тебе заявки
TRAINER_ID = 617898045   # замени на свой ID

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📘 Бесплатные материалы", callback_data="free")],
        [InlineKeyboardButton("💸 Купить 14-дневный план", callback_data="buy_plan")],
        [InlineKeyboardButton("🧑‍🏫 Записаться на ведение", callback_data="coaching")],
        [InlineKeyboardButton("❓ Задать вопрос тренеру", callback_data="ask")],
        [InlineKeyboardButton("ℹ️ О тренере", callback_data="about")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    text = (
        "Привет! Я бот Влада – персонального фитнес-тренера.\n\n"
        "Здесь ты можешь:\n"
        "• получить бесплатные материалы\n"
        "• купить 14-дневный план тренировок\n"
        "• записаться на онлайн/оффлайн-ведение\n"
        "• задать вопрос по тренировкам и питанию\n"
    )

    if update.message:
        await update.message.reply_text(text, reply_markup=reply_markup)
    else:
        await update.callback_query.edit_message_text(text, reply_markup=reply_markup)


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == "free":
        await send_free_materials(query, context)
    elif data == "buy_plan":
        await send_buy_info(query, context)
    elif data == "coaching":
        await start_coaching_flow(query, context)
    elif data == "ask":
        await ask_question(query, context)
    elif data == "about":
        await send_about(query, context)


async def send_free_materials(query, context):
    await query.edit_message_text(
        "Вот мои бесплатные материалы:\n\n"
        "1️⃣ 7 упражнений, которые работают всегда\n"
        "2️⃣ Гайд по гиперэкстензии\n"
        "3️⃣ Как тренироваться после тяжёлого дня\n\n"
        "Сейчас отправлю их тебе файлами 👇"
    )

    chat_id = query.message.chat_id
    files = [
        "14day_home_beautiful.pdf",
        "14day_gym_beautiful.pdf",
    ]
    for f in files:
        try:
            with open(f, "rb") as doc:
                await context.bot.send_document(chat_id, document=doc)
        except FileNotFoundError:
            await context.bot.send_message(chat_id, f"Файл {f} пока не найден на сервере.")


async def send_buy_info(query, context):
    text = (
        "💸 *14-дневный план тренировок (дом / зал)*\n\n"
        "Внутри:\n"
        "• расписанные тренировки на 14 дней\n"
        "• техника упражнений\n"
        "• разминка и заминка\n"
        "• бонус: рекомендации по питанию\n\n"
        "Стоимость:\n"
        "• Дом – 5$\n"
        "• Зал – 5$\n"
        "• Пакет (дом+зал) – 8$\n\n"
        "Чтобы приобрести план, напиши тренеру: @vlad_marshmallow\n"
        "После оплаты ты получишь PDF-файлы."
    )
    await query.edit_message_text(text, parse_mode="Markdown")


async def start_coaching_flow(query, context):
    await query.edit_message_text(
        "🧑‍🏫 Запись на онлайн/оффлайн-ведение.\n\n"
        "Напиши, пожалуйста, сообщение в одном тексте:\n"
        "1) Цель (похудение / набор / здоровье / другое)\n"
        "2) Возраст\n"
        "3) Вес и рост\n"
        "4) Есть ли опыт тренировок\n"
        "5) Тренируешься дома или в зале\n\n"
        "После этого я свяжусь с тобой лично."
    )
    context.user_data["waiting_for_form"] = True


async def ask_question(query, context):
    await query.edit_message_text(
        "Напиши свой вопрос по тренировкам, питанию или восстановлению в одном сообщении.\n"
        "Я получу его лично и отвечу тебе."
    )
    context.user_data["waiting_for_question"] = True


async def send_about(query, context):
    text = (
        "👋 Я Влад — персональный фитнес-тренер.\n\n"
        "Работаю с телом через научный подход:\n"
        "• похудение без откатов\n"
        "• набор мышц\n"
        "• здоровье, гормоны, сон\n"
        "• программы для дома и зала\n\n"
        "Канал: https://t.me/vlad_marshmallow\n"
        "Записаться на ведение: @vlad_marshmallow"
    )
    await query.edit_message_text(text)


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("waiting_for_form"):
        context.user_data["waiting_for_form"] = False

        text = update.message.text
        user = update.message.from_user

        msg = (
            f"🔔 НОВАЯ ЗАЯВКА НА ВЕДЕНИЕ\n\n"
            f"Имя: {user.full_name}\n"
            f"Username: @{user.username}\n"
            f"ID: {user.id}\n\n"
            f"Анкета:\n{text}"
        )
        await context.bot.send_message(chat_id=TRAINER_ID, text=msg)

        await update.message.reply_text(
            "Спасибо! Я получил твою анкету и свяжусь с тобой в ближайшее время ✅"
        )

    elif context.user_data.get("waiting_for_question"):
        context.user_data["waiting_for_question"] = False

        text = update.message.text
        user = update.message.from_user

        msg = (
            f"❓ ВОПРОС ОТ ПОДПИСЧИКА\n\n"
            f"Имя: {user.full_name}\n"
            f"Username: @{user.username}\n"
            f"ID: {user.id}\n\n"
            f"Вопрос:\n{text}"
        )
        await context.bot.send_message(chat_id=TRAINER_ID, text=msg)

        await update.message.reply_text("Спасибо за вопрос! Я отвечу тебе лично ✉️")
    else:
        await update.message.reply_text(
            "Если хочешь открыть меню, напиши /start 😉"
        )


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))

    print("Бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()
