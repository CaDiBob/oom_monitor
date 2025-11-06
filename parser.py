import logging
import os
import re
import subprocess
import datetime
from typing import Optional

logger = logging.getLogger(__name__)


class DmesgParser:
    def __init__(self, state_file_path: str):
        self.state_file_path = state_file_path
        os.makedirs(os.path.dirname(self.state_file_path), exist_ok=True)

    def _get_last_known_timestamp(self) -> datetime.datetime:
        try:
            with open(self.state_file_path, "r") as f:
                timestamp_str = f.read().strip()
                return datetime.datetime.fromisoformat(timestamp_str)
        except (FileNotFoundError, ValueError):
            return datetime.datetime.min

    def _save_newest_timestamp(self, timestamp: datetime.datetime) -> None:
        with open(self.state_file_path, "w") as f:
            f.write(timestamp.isoformat())

    def _parse_dmesg_timestamp(self, line: str) -> Optional[datetime.datetime]:
        match = re.search(r"\[(.*?)\]", line)
        if match:
            timestamp_str = match.group(1)
            try:
                return datetime.datetime.strptime(
                    timestamp_str,
                    "%a %b %d %H:%M:%S %Y",
                )
            except ValueError:
                return None
        return None

    def get_new_kills(self) -> list[str]:
        try:
            result = subprocess.check_output(["dmesg", "-T"], text=True)
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            logger.error("Ошибка выполнения команды dmesg: %s", e)
            return []

        last_known_ts = self._get_last_known_timestamp()
        newest_ts = last_known_ts
        new_kills = []

        lines = result.splitlines()
        for line in lines:
            if "killed process" in line.lower():
                current_ts = self._parse_dmesg_timestamp(line)
                if current_ts and current_ts > last_known_ts:
                    new_kills.append(line)
                    newest_ts = max(newest_ts, current_ts)

        if new_kills:
            self._save_newest_timestamp(newest_ts)

        return new_kills
