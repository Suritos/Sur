import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext

# -----------------------
# ТОКЕН
# -----------------------
TOKEN = "8761641299:AAE1Aoqk2kS7hTOYTVE2cECUMj9z-T6zZiQ"

# -----------------------
# БОТ И ДИСПЕТЧЕР
# -----------------------
bot = Bot(token=TOKEN)
dp = Dispatcher()

# -----------------------
# ДАННЫЕ
# -----------------------
data = {}

# -----------------------
# СОСТОЯНИЯ
# -----------------------
class ExpenseState(StatesGroup):
    item = State()
    price = State()


# -----------------------
# /start
# -----------------------
@dp.message(Command("start"))
async def start(message: Message, state: FSMContext):
    await state.set_state(ExpenseState.item)
    await message.answer("Что ты купил?")


# -----------------------
# ввод товара
# -----------------------
@dp.message(ExpenseState.item)
async def get_item(message: Message, state: FSMContext):
    await state.update_data(item=message.text)
    await state.set_state(ExpenseState.price)
    await message.answer("Сколько это стоило?")


# -----------------------
# ввод цены
# -----------------------
@dp.message(ExpenseState.price)
async def get_price(message: Message, state: FSMContext):
    user_id = message.from_user.id

    try:
        price = float(message.text)
    except ValueError:
        await message.answer("Введите число, например 250")
        return

    user_data = await state.get_data()
    item = user_data["item"]

    data.setdefault(user_id, []).append((item, price))

    await message.answer(
        f"Добавлено: {item} — {price} ₽\n"
        "Можешь добавить ещё /start или написать /stop"
    )

    await state.clear()


# -----------------------
# /stop
# -----------------------
@dp.message(Command("stop"))
async def stop(message: Message):
    await message.answer("Остановлено")


# -----------------------
# /total
# -----------------------
@dp.message(Command("total"))
async def total(message: Message):
    user_id = message.from_user.id
    items = data.get(user_id, [])

    total_sum = sum(price for _, price in items)

    await message.answer(f"💰 Всего потрачено: {total_sum} ₽")


# -----------------------
# /sort
# -----------------------
@dp.message(Command("sort"))
async def sort_items(message: Message):
    user_id = message.from_user.id
    items = data.get(user_id, [])

    if not items:
        await message.answer("Список пуст.")
        return

    sorted_items = sorted(items, key=lambda x: x[1], reverse=True)

    text = "📊 Траты:\n"
    text += "\n".join(f"{i} — {p} ₽" for i, p in sorted_items)

    await message.answer(text)


# -----------------------
# АНТИ-CRASH ЗАПУСК
# -----------------------
async def main():
    while True:
        try:
            print("Бот запущен...")
            await dp.start_polling(bot)

        except Exception as e:
            print("Ошибка, перезапуск через 5 сек:", e)
            await asyncio.sleep(5)


if __name__ == "__main__":
    asyncio.run(main())