from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import MetaTrader5 as mt5

from .parser import TradeSignal


@dataclass
class OrderResult:
    ok: bool
    message: str
    payload: dict[str, Any] | None = None


class MT5Client:
    def __init__(self, login: int, password: str, server: str, path: str | None = None) -> None:
        self.login = login
        self.password = password
        self.server = server
        self.path = path

    def connect(self) -> bool:
        kwargs: dict[str, Any] = {
            "login": self.login,
            "password": self.password,
            "server": self.server,
        }
        if self.path:
            kwargs["path"] = self.path
        return bool(mt5.initialize(**kwargs))

    def shutdown(self) -> None:
        mt5.shutdown()

    def place_market_order(self, signal: TradeSignal, lot: float, magic_number: int) -> OrderResult:
        symbol_info = mt5.symbol_info(signal.symbol)
        if symbol_info is None:
            return OrderResult(False, f"Unknown symbol: {signal.symbol}")

        if not symbol_info.visible:
            mt5.symbol_select(signal.symbol, True)

        tick = mt5.symbol_info_tick(signal.symbol)
        if tick is None:
            return OrderResult(False, f"No tick data for {signal.symbol}")

        is_buy = signal.side == "BUY"
        price = tick.ask if is_buy else tick.bid
        order_type = mt5.ORDER_TYPE_BUY if is_buy else mt5.ORDER_TYPE_SELL

        request: dict[str, Any] = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": signal.symbol,
            "volume": lot,
            "type": order_type,
            "price": price,
            "deviation": 20,
            "magic": magic_number,
            "comment": "ToolTrade Telegram signal",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }

        if signal.sl is not None:
            request["sl"] = signal.sl
        if signal.tp:
            request["tp"] = signal.tp[0]

        result = mt5.order_send(request)
        if result is None:
            return OrderResult(False, "order_send returned None")

        payload = {
            "retcode": getattr(result, "retcode", None),
            "order": getattr(result, "order", None),
            "deal": getattr(result, "deal", None),
            "comment": getattr(result, "comment", None),
        }
        ok = payload["retcode"] == mt5.TRADE_RETCODE_DONE
        message = "Order placed" if ok else f"MT5 retcode={payload['retcode']} comment={payload['comment']}"
        return OrderResult(ok=ok, message=message, payload=payload)
