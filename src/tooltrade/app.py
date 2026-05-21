from __future__ import annotations

import asyncio
from dataclasses import asdict

from .config import load_config
from .mt5_client import MT5Client
from .parser import TradeSignal
from .telegram_client import TelegramSignalReader


def _format_signal(signal: TradeSignal) -> str:
    return f"{signal.side} {signal.symbol} entry={signal.entry} sl={signal.sl} tp={signal.tp} lot={signal.lot}"


async def main() -> None:
    config = load_config()
    mt5_client = MT5Client(config.mt5_login, config.mt5_password, config.mt5_server, config.mt5_path)

    if not mt5_client.connect():
        raise RuntimeError("Could not connect to MetaTrader 5")

    reader = TelegramSignalReader(config.tg_api_id, config.tg_api_hash, config.tg_session, config.tg_channels)

    def on_signal(signal: TradeSignal) -> None:
        print(f"[signal] {_format_signal(signal)}")
        if config.dry_run:
            print(f"[dry-run] {asdict(signal)}")
            return

        lot = signal.lot or config.default_lot
        result = mt5_client.place_market_order(signal, lot=lot, magic_number=config.magic_number)
        print(f"[mt5] {result.message}")
        if result.payload is not None:
            print(f"[mt5-payload] {result.payload}")

    try:
        await reader.start(on_signal)
    finally:
        mt5_client.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
