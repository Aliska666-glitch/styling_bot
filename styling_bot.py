import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, FSInputFile

TOKEN = "8780773661:AAEwj-LEO7bPFO8oU1u3jpi9lH4z-8C4v5k"

bot = Bot(token=TOKEN)
dp = Dispatcher()

styles_data = {
    "Классический": (
        "Элегантность, строгость, сдержанные цвета.",
        "E:\\проект10\\classic1.jpg",
        "E:\\проект10\\classic_star.jpg"
    ),
    "Спортивный": (
        "Удобство, активность, практичность.",
        "E:\\проект10\\sport1.jpg",
        "E:\\проект10\\sport_star.jpg"
    ),
    "Повседневный": (
        "Комфорт, универсальность.",
        "E:\\проект10\\casual1.jpg",
        "E:\\проект10\\casual_star.jpg"
    ),
    "Романтический": (
        "Нежность, пастельные оттенки.",
        "E:\\проект10\\romantic1.jpg",
        "E:\\проект10\\romantic_star.jpg"
    )
}

questions = [
    "1️⃣ Какую одежду Вы выбираете чаще всего?",
    "2️⃣ Какая обувь Вам ближе?",
    "3️⃣ Что для Вас важнее в одежде?",
    "4️⃣ Какой образ жизни лучше всего Вас описывает?",
    "5️⃣ Какие цвета Вы предпочитаете?",
    "6️⃣ Как Вы относитесь к модным трендам?",
    "7️⃣ Какой образ Вам ближе?"
]

coefficients = [1.55, 1.4, 1.6, 1.3, 1.2, 1.1, 1.75]

answers = [
    ["Костюмы, рубашки", "Спортивные костюмы", "Джинсы, футболки", "Платья, юбки"],
    ["Туфли, лоферы", "Кроссовки", "Кеды, ботинки", "Балетки, туфли"],
    ["Элегантность", "Удобство", "Универсальность", "Нежность и эстетика"],
    ["Работа, деловые встречи, официальная среда",
     "Активный образ жизни, спорт, движение",
     "Учеба, прогулки, повседневные дела",
     "Общение, мероприятия, творческая атмосфера"],
    ["Черный, белый, бежевый",
     "Яркие, контрастные",
     "Спокойные, базовые",
     "Пастельные оттенки"],
    ["Предпочитаю классику",
     "Не слежу",
     "Иногда использую",
     "Выбираю романтичные тренды"],
    ["Строгий и аккуратный",
     "Активный и свободный",
     "Удобный и практичный",
     "Легкий и нежный"]
]

users = {}

restart_keyboard = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="🔄 Пройти тест заново")]],
    resize_keyboard=True
)

@dp.message(lambda message: message.text in ["/start", "Старт", "🔄 Пройти тест заново"])
async def start_test(message: types.Message):

    user_id = message.from_user.id

    scores = {}
    for style in styles_data:
        scores[style] = 0

    users[user_id] = {
        "step": 0,
        "scores": scores
    }

    await ask_question(message)

async def ask_question(message: types.Message):

    user_id = message.from_user.id
    step = users[user_id]["step"]

    if step >= len(questions):
        await show_result(message)
        return

    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)

    for answer in answers[step]:
        keyboard.add(KeyboardButton(text=answer))

    await message.answer(questions[step], reply_markup=keyboard)

@dp.message()
async def handle_answer(message: types.Message):

    user_id = message.from_user.id

    if user_id not in users:
        return

    step = users[user_id]["step"]

    if step >= len(questions):
        return

    if message.text not in answers[step]:
        return

    index = answers[step].index(message.text)

    styles_list = list(styles_data.keys())
    chosen_style = styles_list[index]

    users[user_id]["scores"][chosen_style] += coefficients[step]

    users[user_id]["step"] += 1

    await ask_question(message)

async def show_result(message: types.Message):

    user_id = message.from_user.id
    scores = users[user_id]["scores"]

    best_style = ""
    max_score = 0

    for style in scores:
        if scores[style] > max_score:
            max_score = scores[style]
            best_style = style

    description, look, star = styles_data[best_style]

    await message.answer("✨ Ваш стиль: " + best_style)
    await message.answer(description)
    await message.answer_photo(FSInputFile(look), caption="Готовый образ 👗")
    await message.answer_photo(
        FSInputFile(star),
        caption="Пример знаменитости ⭐",
        reply_markup=restart_keyboard
    )

    del users[user_id]

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())