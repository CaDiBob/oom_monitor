from environs import Env


class Config:
    def __init__(self):
        self.env = Env()
        self.env.read_env()

        self.bot_token: str = self.env.str("TELEGRAM_BOT_TOKEN")
        self.chat_ids: list[str] = self.env.list(
            "TELEGRAM_CHAT_IDS",
            subcast=str,
        )
        self.check_interval: int = self.env.int("CHECK_INTERVAL_SECONDS", 300)
        self.state_file_path: str = self.env.str(
            "STATE_FILE_PATH",
            "/app/data/last_oom_kill.timestamp",
        )

        if not self.bot_token:
            raise ValueError("TELEGRAM_BOT_TOKEN не может быть пустым.")
        if not self.chat_ids:
            raise ValueError("TELEGRAM_CHAT_IDS не может быть пустым.")
