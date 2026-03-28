import logging
import os
from pathlib import Path
from typing import Dict, List

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent
IMAGES_DIR = BASE_DIR / "images"

QUESTIONS: List[Dict] = [
    {
        "question": "Какой минерал принят за эталон твёрдости 1 по шкале Мооса?",
        "options": ["Гипс", "Тальк", "Кварц", "Мел из аудитории"],
        "correct": 1,
        "explanation": "Эталон твёрдости 1 по шкале Мооса — тальк.",
    },
    {
        "question": "Какая из перечисленных пород является магматической глубинной?",
        "options": ["Базальт", "Песчаник", "Гранит", "Камень у костра, который выглядит солидно"],
        "correct": 2,
        "explanation": "Гранит — типичная глубинная магматическая порода.",
    },
    {
        "question": "Какой минерал активно реагирует с разбавленной соляной кислотой даже в холодном виде?",
        "options": ["Кварц", "Доломит", "Сахар-рафинад из полевой кружки", "Кальцит"],
        "correct": 3,
        "explanation": "Кальцит активно реагирует с разбавленной HCl даже в холодном виде.",
    },
    {
        "question": "Какая порода образуется при метаморфизме известняка?",
        "options": ["Мрамор", "Известняк, который многое пережил", "Кварцит", "Базальт"],
        "correct": 0,
        "explanation": "При метаморфизме известняка образуется мрамор.",
    },
    {
        "question": "Какой принцип чаще всего используют для относительного датирования осадочных толщ?",
        "options": ["Принцип первичной горизонтальности", "Радиоуглеродный анализ", "Принцип суперпозиции", "Сравнение слоёв по степени суровости"],
        "correct": 2,
        "explanation": "Для относительного датирования осадочных толщ чаще всего используют принцип суперпозиции.",
    },
    {
        "question": "Как называется процесс разрушения и переноса горных пород водой, ветром или льдом?",
        "options": ["Эрозия", "Естественная уборка рельефа", "Выветривание", "Метаморфизм"],
        "correct": 0,
        "explanation": "Эрозия — это разрушение и перенос материала водой, ветром или льдом.",
    },
    {
        "question": "Какой минерал часто называют «золотом дураков»?",
        "options": ["Магнетит", "Пирит", "Блестящая находка, которой рано хвастаться", "Халькопирит"],
        "correct": 1,
        "explanation": "«Золотом дураков» называют пирит.",
    },
    {
        "question": "Что такое лава?",
        "options": ["Вулканический пепел", "Подземная расплавленная масса", "Горячий характер вулкана", "Магма, вышедшая на поверхность"],
        "correct": 3,
        "explanation": "Лава — это магма, вышедшая на поверхность.",
    },
    {
        "question": "Какая порода образуется из песчаника при метаморфизме?",
        "options": ["Мрамор", "Гранит", "Кварцит", "Песчаник, который слишком серьёзно отнёсся к давлению"],
        "correct": 2,
        "explanation": "При метаморфизме песчаника образуется кварцит.",
    },
    {
        "question": "Что точнее всего отличает минерал от горной породы?",
        "options": [
            "Минерал — природное однородное вещество с определённым составом, а порода — всегда смесь разных минералов",
            "Минерал — природное однородное вещество с определённым составом и структурой, а порода — агрегат одного или нескольких минералов",
            "Минерал — это камень с документами",
            "Минерал всегда драгоценный, а порода — нет",
        ],
        "correct": 1,
        "explanation": "Минерал — однородное природное вещество с определённым составом и структурой, а порода — агрегат одного или нескольких минералов.",
    },
    {
        "question": "Какая из перечисленных пород является обломочной осадочной?",
        "options": ["Гранит", "Известняк", "Песок, который уже почти всё понял", "Песчаник"],
        "correct": 3,
        "explanation": "Песчаник — обломочная осадочная порода.",
    },
    {
        "question": "Что показывает геологический разрез?",
        "options": ["Вертикальное строение и залегание пород и слоёв", "Распределение пород только на поверхности", "Схему, из-за которой в маршруте спорят чуть тише", "Только формы рельефа"],
        "correct": 0,
        "explanation": "Геологический разрез показывает вертикальное строение и залегание пород.",
    },
    {
        "question": "Какой минерал имеет твёрдость 7 по шкале Мооса?",
        "options": ["Ортоклаз", "Кальцит", "Кварц", "Защитное стекло телефона геолога"],
        "correct": 2,
        "explanation": "Твёрдость кварца по шкале Мооса — 7.",
    },
    {
        "question": "Какой прибор используют в поле для измерения элементов залегания пород?",
        "options": ["Обычный туристический компас", "Барометр", "Блокнот, карандаш и уверенный вид", "Горный компас или компас-клинометр"],
        "correct": 3,
        "explanation": "Для измерения элементов залегания используют горный компас или компас-клинометр.",
    },
    {
        "question": "Что обычно происходит в зоне схождения океанической и континентальной литосферных плит?",
        "options": ["Континентальная плита погружается под океаническую", "Океаническая плита погружается под континентальную", "Плиты просто расходятся в разные стороны", "Это граница, где плиты предпочли бы переписку"],
        "correct": 1,
        "explanation": "Обычно более плотная океаническая плита погружается под континентальную.",
    },
    {
        "question": "Какая из перечисленных пород имеет вулканическое происхождение?",
        "options": ["Базальт", "Камень из мангальной зоны, подозрительно уверенный в себе", "Гранит", "Гнейс"],
        "correct": 0,
        "explanation": "Базальт — вулканическая порода.",
    },
    {
        "question": "Какой минерал обладает наиболее выраженными магнитными свойствами?",
        "options": ["Гематит", "Магнитик с полевой машины", "Магнетит", "Кварц"],
        "correct": 2,
        "explanation": "Наиболее выраженными магнитными свойствами обладает магнетит.",
    },
    {
        "question": "Как называется граница, на которой литосферные плиты расходятся?",
        "options": ["Конвергентная", "Трансформная", "Граница по взаимному согласию", "Дивергентная"],
        "correct": 3,
        "explanation": "Граница расхождения литосферных плит называется дивергентной.",
    },
    {
        "question": "Какая структура наиболее типична для гранита как глубинной магматической породы?",
        "options": ["Мелкокристаллическая", "Крупнокристаллическая", "Стекловатая", "Ровная и серьёзная, как утренний отчёт"],
        "correct": 1,
        "explanation": "Для гранита типична крупнокристаллическая структура.",
    },
    {
        "question": "Какое сочетание свойств особенно важно для породы-коллектора нефти и газа?",
        "options": ["Пористость и проницаемость", "Высокая пористость даже без хорошей проницаемости", "Высокая твёрдость и красивый блеск", "Умение ладить с углеводородами"],
        "correct": 0,
        "explanation": "Для хорошего коллектора важны и пористость, и проницаемость.",
    },
]

WELCOME_TEXT = (
    "Привет! 👋\n\n"
    "Добро пожаловать в праздничный квиз ко Дню геолога.\n"
    "Тебя ждут 20 вопросов про минералы, породы, плиты и прочие радости недр.\n\n"
    "Нажимай /start в любой момент, чтобы начать заново."
)

INTRO_TEXT = (
    "Начинаем!\n\n"
    "Выбирай ответ кнопкой под картинкой. "
    "После каждого ответа бот обновит и изображение, и вопрос."
)


def get_question_image_path(index: int) -> Path:
    return IMAGES_DIR / f"{index + 1:02d}.png"


def build_question_caption(index: int) -> str:
    q = QUESTIONS[index]
    total = len(QUESTIONS)
    letters = ["A", "B", "C", "D"]

    lines = [f"Вопрос {index + 1} из {total}", "", q["question"], ""]
    for i, option in enumerate(q["options"]):
        lines.append(f"{letters[i]}. {option}")

    return "\n".join(lines)


def build_question_keyboard(index: int) -> InlineKeyboardMarkup:
    buttons = [
        InlineKeyboardButton("A", callback_data=f"{index}:0"),
        InlineKeyboardButton("B", callback_data=f"{index}:1"),
        InlineKeyboardButton("C", callback_data=f"{index}:2"),
        InlineKeyboardButton("D", callback_data=f"{index}:3"),
    ]
    return InlineKeyboardMarkup([buttons[:2], buttons[2:]])


def result_text(score: int, total: int) -> str:
    if score <= 6:
        level = "Ты пока на стадии «интересный камушек»."
    elif score <= 12:
        level = "Уже уверенно: в разговоре про породы не потеряешься."
    elif score <= 17:
        level = "Очень достойно. Похоже, разрезы тебе уже даже нравятся."
    else:
        level = "Геологический авторитет. Даже пирит рядом с тобой ведёт себя скромно."

    return (
        "Квиз завершён! 🎉\n\n"
        f"Твой результат: {score} из {total}\n\n"
        f"{level}\n\n"
        "Нажми «Пройти ещё раз», чтобы начать заново."
    )


async def send_question_message(target, index: int):
    image_path = get_question_image_path(index)
    if not image_path.exists():
        raise FileNotFoundError(f"Не найдена картинка для вопроса {index + 1}: {image_path}")

    with image_path.open("rb") as image_file:
        return await target.reply_photo(
            photo=image_file,
            caption=build_question_caption(index),
            reply_markup=build_question_keyboard(index),
        )


async def edit_question_message(query, index: int) -> None:
    image_path = get_question_image_path(index)
    if not image_path.exists():
        raise FileNotFoundError(f"Не найдена картинка для вопроса {index + 1}: {image_path}")

    with image_path.open("rb") as image_file:
        media = InputMediaPhoto(
            media=image_file,
            caption=build_question_caption(index),
        )
        await query.edit_message_media(
            media=media,
            reply_markup=build_question_keyboard(index),
        )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data["current_q"] = 0
    context.user_data["score"] = 0

    await update.message.reply_text(WELCOME_TEXT)
    await update.message.reply_text(INTRO_TEXT)

    quiz_message = await send_question_message(update.message, 0)
    context.user_data["quiz_message_id"] = quiz_message.message_id


async def handle_answer(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    data = query.data
    if data == "restart":
        context.user_data["current_q"] = 0
        context.user_data["score"] = 0
        await edit_question_message(query, 0)
        return

    try:
        question_index_str, selected_option_str = data.split(":")
        question_index = int(question_index_str)
        selected_option = int(selected_option_str)
    except (ValueError, AttributeError):
        await query.answer("Не удалось прочитать ответ.", show_alert=True)
        return

    current_q = context.user_data.get("current_q", 0)
    score = context.user_data.get("score", 0)

    if question_index != current_q:
        await query.answer("Этот вопрос уже закрыт.", show_alert=False)
        return

    question = QUESTIONS[question_index]
    is_correct = selected_option == question["correct"]

    if is_correct:
        score += 1
        context.user_data["score"] = score
        await query.answer(f"Верно! {question['explanation']}", show_alert=False)
    else:
        correct_option_text = question["options"][question["correct"]]
        await query.answer(
            f"Не совсем. Правильный ответ: {correct_option_text}. {question['explanation']}",
            show_alert=False,
        )

    next_q = current_q + 1
    context.user_data["current_q"] = next_q

    if next_q < len(QUESTIONS):
        await edit_question_message(query, next_q)
    else:
        restart_keyboard = InlineKeyboardMarkup(
            [[InlineKeyboardButton("Пройти ещё раз", callback_data="restart")]]
        )
        await query.edit_message_caption(
            caption=result_text(score, len(QUESTIONS)),
            reply_markup=restart_keyboard,
        )


def validate_images() -> None:
    missing = []
    for i in range(len(QUESTIONS)):
        if not get_question_image_path(i).exists():
            missing.append(f"{i + 1:02d}.png")
    if missing:
        raise RuntimeError(
            "Не найдены картинки для вопросов: " + ", ".join(missing)
        )


def main() -> None:
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("Укажи токен бота в переменной окружения BOT_TOKEN")

    validate_images()

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(handle_answer))
    app.run_polling()


if __name__ == "__main__":
    main()
