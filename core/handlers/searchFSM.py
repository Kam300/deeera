from aiogram import Router, F, Bot
from aiogram.types import Message
from database import DBManeger
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from core.settings import get_settings
from core.keyboards.subscription_kb import get_subscription_keyboard

searchrouter = Router()
db_maneger = DBManeger('movies.db')
settings = get_settings('.env')

class SearchInfo(StatesGroup):
    film_code = State()

@searchrouter.message(F.text == 'Поиск🔍')
async def get_code(message: Message, state: FSMContext, bot: Bot):
    # Проверяем подписку на канал
    try:
        member = await bot.get_chat_member(
            chat_id=settings.bots.channel_id, 
            user_id=message.from_user.id
        )
        if member.status in ['left', 'kicked']:
            text = (
                "⚠️ <b>Для использования бота необходимо подписаться на наш канал!</b>\n\n"
                "👉 Подпишитесь на канал и нажмите кнопку «Я подписался» ниже."
            )
            keyboard = get_subscription_keyboard(settings.bots.channel_id)
            await message.answer(text, reply_markup=keyboard, parse_mode="HTML")
            return
    except Exception as e:
        print(f"Ошибка проверки подписки: {e}")
    
    await state.set_state(SearchInfo.film_code)
    await message.answer('Введите код фильма')

@searchrouter.message(SearchInfo.film_code)
async def search_film(message: Message, state: FSMContext):
    await state.update_data(film_code=message.text)
    data = await state.get_data()
    try:
        film_id = data['film_code']
        name, link = db_maneger.search_film(film_id)
        if name and link:
            await message.answer(f'Название: {name}\nСсылка: {link}')
        else:
            await message.answer('Фильм с таким кодом не найден')
    except:
        await message.answer('Фильм с таким кодом не найден')
    
    await state.clear()