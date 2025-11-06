import logging
import telegram
import asyncio

logger = logging.getLogger(__name__)
handler_error_logger = logging.getLogger("telegram_handler_error")


class TelegramNotifier:
    def __init__(self, bot_token: str, chat_ids: list[str]):
        self.bot = telegram.Bot(token=bot_token)
        self.chat_ids = chat_ids

    async def _send_async(self, text: str) -> None:
        tasks = []
        for chat_id in self.chat_ids:
            task = self.bot.send_message(
                chat_id=chat_id,
                text=text,
                parse_mode="Markdown",
            )
            tasks.append(task)
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    def send_message(self, text: str) -> None:
        try:
            asyncio.run(self._send_async(text))
        except Exception as e:
            logger.error(
                "Не удалось запустить отправку сообщений: %s",
                e,
            )


class TelegramLogsHandler(logging.Handler):
    def __init__(self, notifier: TelegramNotifier):
        super().__init__()
        self.notifier = notifier

    def emit(self, record: logging.LogRecord) -> None:
        log_entry = self.format(record)
        try:
            self.notifier.send_message(log_entry)
        except Exception as e:
            handler_error_logger.error(
                "Ошибка отправки в Telegram из хендлера: %s",
                e,
            )
