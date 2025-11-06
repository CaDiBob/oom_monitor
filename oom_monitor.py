import time
import logging
from config import Config
from parser import DmesgParser
from notifier import TelegramNotifier, TelegramLogsHandler


class OomMonitor:
    def __init__(self):
        self.config = Config()
        self.notifier = TelegramNotifier(
            self.config.bot_token,
            self.config.chat_ids,
        )
        self.parser = DmesgParser(self.config.state_file_path)
        self.logger = self._setup_logger()

    def _setup_logger(self) -> logging.Logger:
        logger = logging.getLogger('oom_monitor_app')
        logger.setLevel(logging.INFO)
        logger.propagate = False

        console_handler = logging.StreamHandler()
        console_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)

        tg_handler = TelegramLogsHandler(self.notifier)
        tg_handler.setLevel(logging.CRITICAL)
        logger.addHandler(tg_handler)

        return logger

    def check(self) -> None:
        self.logger.info("Выполняю проверку OOM Kill...")
        new_kills = self.parser.get_new_kills()

        if new_kills:
            self.logger.info(
                "Найдено %s новых записей об OOM Kill. Отправляю уведомления.",
                len(new_kills),
            )
            for kill in new_kills:
                message = f"🚨 **OOM Kill Detected!** 🚨\n\n```\n{kill}\n```"
                self.logger.critical(message)
        else:
            self.logger.info("Новых записей об OOM Kill не найдено.")

    def run(self) -> None:
        self.logger.info(
            "Монитор OOM Kill запущен. Проверка каждые %s секунд.",
            self.config.check_interval,
        )
        try:
            while True:
                self.check()
                time.sleep(self.config.check_interval)
        except KeyboardInterrupt:
            self.logger.info("Мониторинг остановлен вручную.")
        except Exception as e:
            self.logger.critical(
                "Произошла непредвиденная ошибка в главном цикле: %s",
                e,
                exc_info=True,
            )


def main():
    try:
        monitor = OomMonitor()
        monitor.run()
    except ValueError as e:
        logging.basicConfig(
            level=logging.ERROR,
            format='%(asctime)s - %(levelname)s - %(message)s',
        )
        logging.error(
            "Ошибка конфигурации: %s",
            e,
        )
    except Exception as e:
        logging.basicConfig(
            level=logging.ERROR,
            format='%(asctime)s - %(levelname)s - %(message)s',
        )
        logging.error(
            "Произошла непредвиденная ошибка при запуске: %s",
            e,
            exc_info=True)


if __name__ == "__main__":
    main()
