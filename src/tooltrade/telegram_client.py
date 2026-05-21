from __future__ import annotations

from collections.abc import Callable

from telethon import TelegramClient, events

from .parser import TradeSignal, parse_signal


class TelegramSignalReader:
    def __init__(self, api_id: int, api_hash: str, session_name: str, channels: list[str]) -> None:
        self.client = TelegramClient(session_name, api_id, api_hash)
        self.channels = channels

    async def start(self, on_signal: Callable[[TradeSignal], None]) -> None:
        @self.client.on(events.NewMessage(chats=self.channels or None))
        async def handler(event: events.NewMessage.Event) -> None:
            text = event.message.message or ""
            signal = parse_signal(text)
            if signal is not None:
                on_signal(signal)

        await self.client.start()
        await self.client.run_until_disconnected()
