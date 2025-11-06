from config import Config
from notifier import TelegramNotifier


def test_telegram_notification():
    """Тестирует отправку уведомления в Telegram."""
    print("Начинаю тестирование отправки в Telegram...")

    try:
        # 1. Загружаем конфигурацию
        config = Config()
        print("Конфигурация загружена успешно.")

        # 2. Создаем нотификатор
        notifier = TelegramNotifier(config.bot_token, config.chat_ids)
        print("Нотификатор создан.")

        # 3. Отправляем тестовое сообщение напрямую
        test_message = ("🧪 **Тестовое уведомление** 🧪\n\n"
                        "Это тест из OOM Monitor. Если вы видите"
                        " это сообщение, значит, все работает!")
        print("Отправляю тестовое сообщение...")
        notifier.send_message(test_message)
        print("Сообщение успешно отправлено в Telegram!")

    except ValueError as e:
        print(f"❌ Ошибка конфигурации: {e}")
        print("Проверьте, что вы правильно заполнили файл .env")
    except Exception as e:
        print(f"❌ Произошла непредвиденная ошибка: {e}")


if __name__ == "__main__":
    test_telegram_notification()
