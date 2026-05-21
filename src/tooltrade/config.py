from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv


@dataclass(frozen=True)
class AppConfig:
    tg_api_id: int
    tg_api_hash: str
    tg_session: str
    tg_channels: list[str]
    mt5_login: int
    mt5_password: str
    mt5_server: str
    mt5_path: str | None
    default_lot: float
    magic_number: int
    dry_run: bool


def load_config(env_path: str | Path = ".env") -> AppConfig:
    load_dotenv(env_path)

    channels_raw = os.getenv("TG_CHANNELS", "")
    tg_channels = [channel.strip() for channel in channels_raw.split(",") if channel.strip()]

    mt5_path = os.getenv("MT5_PATH", "").strip() or None
    dry_run_raw = os.getenv("DRY_RUN", "true").strip().lower()

    return AppConfig(
        tg_api_id=int(os.environ["TG_API_ID"]),
        tg_api_hash=os.environ["TG_API_HASH"],
        tg_session=os.getenv("TG_SESSION", "tooltrade.session"),
        tg_channels=tg_channels,
        mt5_login=int(os.environ["MT5_LOGIN"]),
        mt5_password=os.environ["MT5_PASSWORD"],
        mt5_server=os.environ["MT5_SERVER"],
        mt5_path=mt5_path,
        default_lot=float(os.getenv("DEFAULT_LOT", "0.10")),
        magic_number=int(os.getenv("MAGIC_NUMBER", "20260521")),
        dry_run=dry_run_raw in {"1", "true", "yes", "on"},
    )
