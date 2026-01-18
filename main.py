"""
Основной файл Telegram-бота для генерации логотипов
"""
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes
)
from config import (
    TELEGRAM_BOT_TOKEN,
    STABILITY_API_KEY,
    MESSAGES
)
from generator import LogoGenerator

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Инициализация генератора
generator = None
try:
    if STABILITY_API_KEY:
        generator = LogoGenerator()
        logger.info("Генератор логотипов инициализирован успешно")
    else:
        logger.warning("STABILITY_API_KEY не установлен, генератор не будет работать")
except Exception as e:
    logger.error(f"Ошибка инициализации генератора: {e}")
    generator = None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start"""
    await update.message.reply_text(MESSAGES['start'])


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /help"""
    await update.message.reply_text(MESSAGES['help'])


async def generate_logo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик текстовых сообщений для генерации логотипов"""
    # Проверяем наличие генератора
    if generator is None:
        await update.message.reply_text(MESSAGES['no_token'])
        return
    
    # Получаем текст запроса
    user_prompt = update.message.text.strip()
    
    if not user_prompt:
        await update.message.reply_text(MESSAGES['empty_request'])
        return
    
    # Отправляем сообщение о начале обработки
    processing_message = await update.message.reply_text(MESSAGES['processing'])
    
    try:
        # Генерируем логотип
        logger.info(f"Генерация логотипа для пользователя {update.effective_user.id}: {user_prompt}")
        outputs = generator.generate_logo(user_prompt)
        
        if not outputs:
            await processing_message.edit_text(MESSAGES['error'])
            return
        
        # Отправляем сгенерированные изображения
        for image_data in outputs:
            try:
                # Проверяем валидность изображения
                if not generator.validate_image(image_data):
                    logger.warning("Невалидное изображение получено")
                    continue
                
                # Отправляем изображение пользователю
                image_data.seek(0)
                await update.message.reply_photo(
                    photo=image_data,
                    caption=f"🎨 Логотип по запросу: {user_prompt}"
                )
                logger.info(f"Логотип успешно отправлен пользователю {update.effective_user.id}")
            
            except Exception as e:
                logger.error(f"Ошибка при отправке изображения: {e}")
                await processing_message.edit_text(
                    f"❌ Ошибка при обработке изображения: {str(e)}"
                )
                return
        
        # Удаляем сообщение о обработке
        await processing_message.delete()
    
    except ValueError as e:
        # Ошибки конфигурации (отсутствие токена и т.д.)
        logger.error(f"Ошибка конфигурации: {e}")
        await processing_message.edit_text(
            f"❌ Ошибка конфигурации: {str(e)}\n\n"
            f"Проверьте настройки бота и убедитесь, что REPLICATE_API_TOKEN установлен в .env файле."
        )
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Ошибка при генерации логотипа: {e}")
        
        # Проверяем, является ли это ошибкой аутентификации
        if "401" in error_msg or "Unauthenticated" in error_msg or "authentication" in error_msg.lower() or "403" in error_msg:
            await processing_message.edit_text(
                "❌ Ошибка аутентификации с Stability AI API.\n\n"
                "Проверьте:\n"
                "1. Правильность STABILITY_API_KEY в файле .env\n"
                "2. Что ключ активен на https://platform.stability.ai/account/keys\n"
                "3. Что у вас есть достаточный баланс на аккаунте\n\n"
                "Убедитесь, что файл .env находится в корне проекта и содержит:\n"
                "STABILITY_API_KEY=ваш_ключ"
            )
        else:
            await processing_message.edit_text(MESSAGES['error'])
            await update.message.reply_text(
                f"Детали ошибки: {error_msg}\n\nПопробуй изменить описание или повторить запрос позже."
            )


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик ошибок"""
    logger.error(f"Ошибка при обработке обновления: {context.error}")
    
    if update and update.message:
        try:
            await update.message.reply_text(
                "❌ Произошла непредвиденная ошибка. Попробуй еще раз."
            )
        except Exception:
            pass


def main() -> None:
    """Основная функция запуска бота"""
    # Проверяем наличие токена
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN не установлен!")
        print("⚠️ Ошибка: TELEGRAM_BOT_TOKEN не найден в переменных окружения!")
        print("Создайте файл .env и добавьте туда TELEGRAM_BOT_TOKEN=ваш_токен")
        return
    
    if not STABILITY_API_KEY:
        logger.error("STABILITY_API_KEY не установлен!")
        print("⚠️ Ошибка: STABILITY_API_KEY не найден в переменных окружения!")
        print("Создайте файл .env и добавьте туда STABILITY_API_KEY=ваш_ключ")
        return
    
    # Проверяем формат ключа при запуске
    if len(STABILITY_API_KEY) < 20:
        logger.error(f"Неверный формат STABILITY_API_KEY: слишком короткий")
        print("="*60)
        print("❌ ОШИБКА: Неверный формат STABILITY_API_KEY!")
        print("="*60)
        print(f"Текущий ключ слишком короткий (длина: {len(STABILITY_API_KEY)})")
        print("\n📝 Как получить правильный ключ:")
        print("1. Зарегистрируйтесь на https://platform.stability.ai")
        print("2. Перейдите на https://platform.stability.ai/account/keys")
        print("3. Создайте новый API ключ")
        print("4. Обновите файл .env:")
        print("   STABILITY_API_KEY=ваш_ключ_здесь")
        print("\n⚠️ Убедитесь, что в .env файле нет пробелов или кавычек!")
        print("="*60)
        return
    
    # Создаем приложение
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Регистрируем обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, generate_logo))
    application.add_error_handler(error_handler)
    
    # Запускаем бота
    logger.info("Бот запущен и готов к работе!")
    print("🤖 Бот запущен! Нажми Ctrl+C для остановки.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
