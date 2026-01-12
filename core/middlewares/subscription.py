from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from typing import Callable, Dict, Any, Awaitable, Union
from core.keyboards.subscription_kb import get_subscription_keyboard


class SubscriptionMiddleware(BaseMiddleware):
    """Middleware для проверки подписки на канал"""
    
    def __init__(self, channel_id: str):
        self.channel_id = channel_id
        super().__init__()
    
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Union[Message, CallbackQuery],
        data: Dict[str, Any]
    ) -> Any:
        # Получаем user_id в зависимости от типа события
        if isinstance(event, CallbackQuery):
            user_id = event.from_user.id
            # Пропускаем callback для проверки подписки
            if event.data == "check_subscription":
                return await handler(event, data)
        else:
            user_id = event.from_user.id
            # Пропускаем команду /start для первого сообщения
            if event.text and event.text.startswith('/start'):
                # Но всё равно проверяем подписку
                pass
        
        bot = data.get('bot')
        
        try:
            member = await bot.get_chat_member(chat_id=self.channel_id, user_id=user_id)
            
            # Проверяем статус пользователя в канале
            if member.status in ['left', 'kicked']:
                await self._send_subscription_required(event, bot)
                return  # Блокируем выполнение обработчика
                
        except Exception as e:
            # Если не можем проверить подписку (бот не админ и т.д.)
            # Пропускаем пользователя
            print(f"Ошибка проверки подписки: {e}")
            pass
        
        return await handler(event, data)
    
    async def _send_subscription_required(self, event: Union[Message, CallbackQuery], bot):
        """Отправить сообщение о необходимости подписки"""
        text = (
            "⚠️ <b>Для использования бота необходимо подписаться на наш канал!</b>\n\n"
            "👉 Подпишитесь на канал и нажмите кнопку «Я подписался» ниже."
        )
        keyboard = get_subscription_keyboard(self.channel_id)
        
        if isinstance(event, CallbackQuery):
            await event.answer("Вы не подписаны на канал!", show_alert=True)
            await event.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")
        else:
            await event.answer(text, reply_markup=keyboard, parse_mode="HTML")
