from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_subscription_keyboard(channel_id: str) -> InlineKeyboardMarkup:
    """Создать клавиатуру с кнопками подписки на канал"""
    
    # Формируем ссылку на канал
    if channel_id.startswith('@'):
        channel_link = f"https://t.me/{channel_id[1:]}"
    elif channel_id.startswith('-100'):
        # Для приватных каналов нужна invite-ссылка
        channel_link = f"https://t.me/c/{channel_id[4:]}"
    else:
        channel_link = f"https://t.me/{channel_id}"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔗 Подписаться на канал", url=channel_link)],
        [InlineKeyboardButton(text="✅ Я подписался", callback_data="check_subscription")]
    ])
    
    return keyboard
