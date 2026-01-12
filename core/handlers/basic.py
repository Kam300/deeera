from aiogram import Router, Bot, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from database import DBManeger
from core.keyboards.commands import set_commands
from core.keyboards.help_keyboard import help_keyboard
from core.keyboards.subscription_kb import get_subscription_keyboard
from core.settings import get_settings

basicrouter = Router()
db_maneger = DBManeger('movies.db')
settings = get_settings('.env')

@basicrouter.startup()
async def start_bot(bot: Bot):
    await bot.send_message(settings.bots.admin_id, text='Bot started')
@basicrouter.shutdown()
async def start_bot(bot: Bot):
    await bot.send_message(settings.bots.admin_id, text='Bot stoped')

@basicrouter.message(Command(commands=['start']))
async def get_start(message: Message, bot: Bot):
    await set_commands(bot)
    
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
    
    await message.answer(
        'Привет! Я бот для поиска фильмов по коду.\nЖми кнопку ниже для поиска!', 
        reply_markup=help_keyboard
    )


@basicrouter.callback_query(F.data == "check_subscription")
async def check_subscription_callback(callback: CallbackQuery, bot: Bot):
    """Обработчик кнопки 'Я подписался'"""
    try:
        member = await bot.get_chat_member(
            chat_id=settings.bots.channel_id, 
            user_id=callback.from_user.id
        )
        
        if member.status not in ['left', 'kicked']:
            # Пользователь подписан
            await callback.message.edit_text(
                "✅ <b>Спасибо за подписку!</b>\n\n"
                "Теперь вы можете пользоваться ботом. Жми кнопку ниже для поиска!",
                parse_mode="HTML"
            )
            await callback.message.answer(
                'Привет! Я бот для поиска фильмов по коду.\nЖми кнопку ниже для поиска!',
                reply_markup=help_keyboard
            )
            await callback.answer("Подписка подтверждена! ✅")
        else:
            # Пользователь не подписан
            await callback.answer("❌ Вы ещё не подписались на канал!", show_alert=True)
            
    except Exception as e:
        print(f"Ошибка проверки подписки: {e}")
        await callback.answer("Произошла ошибка при проверке подписки", show_alert=True)

