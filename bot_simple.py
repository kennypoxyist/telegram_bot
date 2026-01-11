"""
ПРОСТОЙ вариант Telegram Media Downloader Bot
Для быстрого запуска - копируй, замени токен, запусти
"""

import telebot
import requests
from telebot import types

# ⚠️ ВАЖНО: Замени это на твой токен от @BotFather
BOT_TOKEN = "ВСТАВЬ_ТОКЕН_ОТ_BOTFATHER_ЗДЕСЬ"
bot = telebot.TeleBot(BOT_TOKEN)

# ============================================
# Функция скачивания через Cobalt API (бесплатно)
# ============================================

def download_media(url: str):
    """
    Скачивает медиа с YouTube, Instagram, Pinterest, SoundCloud, TikTok и др.
    Работает через Cobalt API (абсолютно бесплатно, без регистрации)
    """
    try:
        # Заголовки запроса
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
        
        # Тело запроса
        payload = {
            "url": url,
            "downloadMode": "auto"
        }
        
        # Делаем запрос к Cobalt API
        response = requests.post(
            "https://api.cobalt.tools/api/json",
            json=payload,
            headers=headers,
            timeout=30
        )
        
        # Проверяем ответ
        if response.status_code == 200:
            data = response.json()
            
            if data.get("status") == "success":
                # Успех! Возвращаем ссылку для скачивания
                return {
                    "success": True,
                    "url": data.get("url"),
                    "filename": data.get("filename", "media_file")
                }
            else:
                # Ошибка от API
                return {
                    "success": False,
                    "error": data.get("error", {}).get("message", "Неизвестная ошибка")
                }
        else:
            return {
                "success": False,
                "error": f"API ответил кодом {response.status_code}"
            }
    
    except requests.exceptions.Timeout:
        return {
            "success": False,
            "error": "Timeout - сервер слишком долго отвечает"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


# ============================================
# Обработчики команд
# ============================================

@bot.message_handler(commands=['start', 'help', 'помощь', 'старт'])
def start(message):
    """Приветственное сообщение"""
    text = """
🎬 *Telegram Media Downloader Bot*

Скачивай видео и аудио с:
✅ YouTube
✅ Instagram (Reels, видео, фото)
✅ Pinterest
✅ SoundCloud
✅ TikTok
✅ И ещё 50+ платформ!

*Как использовать:*
1️⃣ Найди видео на социальной сети
2️⃣ Скопируй ссылку
3️⃣ Отправь ссылку боту

*Примеры:*
`https://www.youtube.com/watch?v=dQw4w9WgXcQ`
`https://www.instagram.com/p/ABC123/`
`https://www.soundcloud.com/artist/track`

Размер без ограничений! 🚀
Абсолютно бесплатно! 🎁
    """
    bot.send_message(message.chat.id, text, parse_mode='Markdown')


@bot.message_handler(func=lambda msg: True)
def handle_message(message):
    """Обработка всех остальных сообщений (поиск ссылок)"""
    text = message.text.strip()
    
    # Проверяем, что это похоже на ссылку
    if not text.startswith(('http://', 'https://', 'www.')):
        bot.reply_to(
            message,
            "❌ Это не похоже на ссылку.\n\n"
            "Пожалуйста отправьте ссылку на видео или аудио:\n"
            "`https://www.youtube.com/watch?v=...`",
            parse_mode='Markdown'
        )
        return
    
    # Дополняем URL если нужно
    if text.startswith('www.'):
        text = 'https://' + text
    
    # Отправляем статус "обработка"
    status_msg = bot.send_message(
        message.chat.id,
        "⏳ *Обработка...* Это может занять 30-60 секунд",
        parse_mode='Markdown'
    )
    
    # Скачиваем медиа
    result = download_media(text)
    
    if result["success"]:
        # УСПЕХ! Отправляем ссылку для скачивания
        download_url = result["url"]
        filename = result.get("filename", "media")
        
        response_text = f"""
✅ *Готово к скачиванию!*

📝 *Файл:* `{filename}`

[📥 СКАЧАТЬ ФАЙЛ]({download_url})

Нажмите на ссылку выше или скопируйте её в браузер.
        """
        
        bot.edit_message_text(
            response_text,
            message.chat.id,
            status_msg.message_id,
            parse_mode='Markdown'
        )
    
    else:
        # ОШИБКА
        error = result["error"]
        
        response_text = f"""
❌ *Ошибка при обработке*

Причина: `{error}`

*Что можно попробовать:*
1. Убедитесь, что ссылка правильная
2. Видео может быть защищено авторским правом
3. Попробуйте позже (возможно, API перегружен)
4. Отправьте другую ссылку

ℹ️ Поддерживаемые сайты: YouTube, Instagram, Pinterest, SoundCloud, TikTok и другие
        """
        
        bot.edit_message_text(
            response_text,
            message.chat.id,
            status_msg.message_id,
            parse_mode='Markdown'
        )


# ============================================
# Запуск бота
# ============================================

if __name__ == "__main__":
    print("🤖 Бот запущен!")
    print("Ожидание сообщений...")
    print("Нажмите Ctrl+C для остановки")
    
    try:
        # Polling режим (подойдёт для локального тестирования и облачного хостинга)
        bot.infinity_polling(timeout=30, long_polling_timeout=30)
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        # Перезагрузка при ошибке
        bot.infinity_polling()
