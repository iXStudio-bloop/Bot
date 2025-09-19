from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
    ReplyKeyboardMarkup, KeyboardButton
)
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes
)

TOKEN = "8362257791:AAEX1AeXf5jER8CkPRQl4bdKGHfvjQTJ8qs"
ADMIN_ID = 5998077910  # твой Telegram ID

# Тарифы
TARIFFS = {
    "site_basic": {"name": "Обычный сайт", "price": 15},
    "site_buttons": {"name": "Сайт с кнопками", "price": 25},
    "site_game": {"name": "Сайт игра", "price": 30},
}

# Хранилище корзин (в памяти)
carts = {}

def main_menu():
    return ReplyKeyboardMarkup(
        [
            [KeyboardButton("🛠 Заказать сайт")],
            [KeyboardButton("🛒 Корзина")],
            [KeyboardButton("🌐 Возможности сайтов")],
        ],
        resize_keyboard=True
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! 👋 Я помогу тебе заказать сайт от WolfiX.\n"
        "Ориентируйся по кнопкам ниже.",
        reply_markup=main_menu()
    )

# ==== Заказать сайт ====
async def order_sites(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if user_id not in carts:
        carts[user_id] = set()

    keyboard = []
    for key, item in TARIFFS.items():
        selected = "✅ " if key in carts[user_id] else ""
        button = InlineKeyboardButton(
            f"{selected}{item['name']} [{item['price']}⭐️]",
            callback_data=f"toggle_{key}"
        )
        keyboard.append([button])

    await update.message.reply_text(
        "_Подробнее о каждом сайте во вкладке «Возможности сайтов»_",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def toggle_tariff(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    if user_id not in carts:
        carts[user_id] = set()

    tariff = query.data.replace("toggle_", "")
    if tariff in carts[user_id]:
        carts[user_id].remove(tariff)
    else:
        carts[user_id].add(tariff)

    # обновляем клавиатуру
    keyboard = []
    for key, item in TARIFFS.items():
        selected = "✅ " if key in carts[user_id] else ""
        button = InlineKeyboardButton(
            f"{selected}{item['name']} [{item['price']}⭐️]",
            callback_data=f"toggle_{key}"
        )
        keyboard.append([button])

    await query.edit_message_reply_markup(InlineKeyboardMarkup(keyboard))

# ==== Корзина ====
async def show_cart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if user_id not in carts or not carts[user_id]:
        await update.message.reply_text("Твоя корзина пуста 🛒", reply_markup=main_menu())
        return

    items = [f"- {TARIFFS[key]['name']} [{TARIFFS[key]['price']}⭐️]" for key in carts[user_id]]
    total = sum(TARIFFS[key]["price"] for key in carts[user_id])

    text = "🛒 Твоя корзина:\n" + "\n".join(items) + f"\n\nИтого: {total}⭐️"

    keyboard = [
        [InlineKeyboardButton("🎁 Оплатить подарком Stars", callback_data="pay_stars")],
        [InlineKeyboardButton("✅ Я оплатил", callback_data="confirm_payment")]
    ]

    await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def cart_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    username = query.from_user.username or query.from_user.first_name

    if query.data == "pay_stars":
        await query.message.reply_text(
            "🎁 Чтобы оплатить, отправь подарок Stars вручную разработчику.\n"
            "После этого нажми кнопку «✅ Я оплатил»."
        )

    elif query.data == "confirm_payment":
        items = [f"- {TARIFFS[key]['name']} [{TARIFFS[key]['price']}⭐️]" for key in carts[user_id]]
        total = sum(TARIFFS[key]["price"] for key in carts[user_id])

        await context.bot.send_message(
            ADMIN_ID,
            f"📩 Новый заказ от @{username}!\n"
            f"Выбрал:\n" + "\n".join(items) + f"\nИтого: {total}⭐️"
        )
        await query.message.reply_text("Спасибо за заказ! 🚀 Я передал информацию разработчику.")

# ==== Возможности сайтов ====
async def show_features(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "🌐 Возможности сайтов:\n\n"
        "_Обычный сайт_ — визитка, landing page\n"
        "_Сайт с кнопками_ — интерактивный, с навигацией\n"
        "_Сайт-игра_ — с мини-игрой прямо на сайте\n"
    )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_menu())

# ==== Router ====
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Text("🛠 Заказать сайт"), order_sites))
    app.add_handler(MessageHandler(filters.Text("🛒 Корзина"), show_cart))
    app.add_handler(MessageHandler(filters.Text("🌐 Возможности сайтов"), show_features))
    app.add_handler(CallbackQueryHandler(toggle_tariff, pattern="^toggle_"))
    app.add_handler(CallbackQueryHandler(cart_buttons, pattern="^(pay_stars|confirm_payment)$"))

    app.run_polling()

if __name__ == "__main__":
    main()