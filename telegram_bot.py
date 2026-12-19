import asyncio
import os
import sqlite3
from decimal import Decimal, InvalidOperation

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery,
)
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

# Set BOT_TOKEN in your environment before launching.
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Custom emoji IDs supplied by you.
EMOJI_BALANCE = "5942888527409716811"
EMOJI_PLAY = "5841551282321497604"
EMOJI_MENU = "5940665040020446952"
EMOJI_DOLLAR = "5321157346632698574"
EMOJI_DEPOSIT = "5940792012138619134"
EMOJI_WITHDRAW = "5942872979628105705"

DB_PATH = "bot_data.sqlite3"


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                balance TEXT NOT NULL DEFAULT '0.00'
            )
        """)
        db.commit()


def get_balance(user_id: int) -> Decimal:
    with sqlite3.connect(DB_PATH) as db:
        db.execute(
            "INSERT OR IGNORE INTO users (user_id, balance) VALUES (?, '0.00')",
            (user_id,),
        )
        row = db.execute(
            "SELECT balance FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
        db.commit()
    return Decimal(row[0])


def main_keyboard() -> ReplyKeyboardMarkup:
    # Telegram reply-keyboard buttons do not support custom-emoji entities.
    # Standard emoji are used here; custom emoji IDs are used in messages below.
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="💰 Баланс"),
                KeyboardButton(text="🎮 Играть"),
                KeyboardButton(text="🗂 Меню"),
            ]
        ],
        resize_keyboard=True,
        is_persistent=True,
    )


def balance_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📥 Пополнить", callback_data="deposit"),
                InlineKeyboardButton(text="📤 Вывести", callback_data="withdraw"),
            ]
        ]
    )


def custom_emoji(emoji_id: str, fallback: str) -> str:
    return f'<tg-emoji emoji-id="{emoji_id}">{fallback}</tg-emoji>'


dp = Dispatcher()


@dp.message(CommandStart())
async def start(message: Message) -> None:
    get_balance(message.from_user.id)
    await message.answer(
        "Добро пожаловать! Выбери нужный раздел 👇",
        reply_markup=main_keyboard(),
    )


@dp.message(Command("menu"))
@dp.message(F.text.in_({"🗂 Меню", "Меню"}))
async def menu(message: Message) -> None:
    await message.answer(
        "🗂 <b>Меню</b>\n\nРазделы:\n• 💰 Баланс\n• 🎮 Играть",
        reply_markup=main_keyboard(),
    )


@dp.message(F.text.in_({"💰 Баланс", "Баланс"}))
async def show_balance(message: Message) -> None:
    balance = get_balance(message.from_user.id)
    text = (
        f'{custom_emoji(EMOJI_DOLLAR, "💵")} '
        f"<b>Баланс: {balance:.2f} $</b>"
    )
    await message.answer(
        text,
        reply_markup=balance_keyboard(),
        parse_mode=ParseMode.HTML,
    )


@dp.message(F.text.in_({"🎮 Играть", "Играть"}))
async def play(message: Message) -> None:
    await message.answer(
        "🎮 Раздел игр пока в разработке. Скоро здесь появятся игры!",
        reply_markup=main_keyboard(),
    )


@dp.callback_query(F.data == "deposit")
async def deposit(callback: CallbackQuery) -> None:
    await callback.answer()
    await callback.message.answer(
        "📥 <b>Пополнение</b>\n\nРаздел пока не подключён. "
        "Позже добавим способы оплаты.",
        parse_mode=ParseMode.HTML,
    )


@dp.callback_query(F.data == "withdraw")
async def withdraw(callback: CallbackQuery) -> None:
    await callback.answer()
    await callback.message.answer(
        "📤 <b>Вывод средств</b>\n\nРаздел пока не подключён. "
        "Позже добавим правила и реквизиты для вывода.",
        parse_mode=ParseMode.HTML,
    )


async def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError(
            "Не найден BOT_TOKEN. Укажи токен бота в переменной окружения BOT_TOKEN."
        )

    init_db()
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
