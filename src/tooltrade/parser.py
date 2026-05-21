from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class TradeSignal:
    side: str
    symbol: str
    entry: float | None = None
    sl: float | None = None
    tp: list[float] | None = None
    lot: float | None = None
    raw: str = ""


SIDE_PATTERN = re.compile(r"\b(BUY|SELL)\b", re.IGNORECASE)
SYMBOL_PATTERN = re.compile(r"\b([A-Z]{6}|XAUUSD|XAGUSD|GOLD|SILVER|US30|NAS100|GER40|BTCUSD|ETHUSD)\b", re.IGNORECASE)
NUMBER_PATTERN = re.compile(r"(?<!\w)(\d+(?:[.,]\d+)?)(?!\w)")

SYMBOL_ALIASES = {
    "GOLD": "XAUUSD",
    "XAU": "XAUUSD",
    "SILVER": "XAGUSD",
    "XAG": "XAGUSD",
}


def _normalize_symbol(symbol: str) -> str:
    return SYMBOL_ALIASES.get(symbol.upper(), symbol.upper())


def _to_float(value: str) -> float:
    return float(value.replace(",", "."))


def parse_signal(text: str) -> TradeSignal | None:
    side_match = SIDE_PATTERN.search(text)
    symbol_match = SYMBOL_PATTERN.search(text)
    if not side_match or not symbol_match:
        return None

    side = side_match.group(1).upper()
    symbol = _normalize_symbol(symbol_match.group(1))

    numbers = [_to_float(match) for match in NUMBER_PATTERN.findall(text)]
    label_map: dict[str, float] = {}
    for line in text.splitlines():
        line_lower = line.lower()
        line_numbers = [_to_float(match) for match in NUMBER_PATTERN.findall(line)]
        if not line_numbers:
            continue
        if "sl" in line_lower and "sl" not in label_map:
            label_map["sl"] = line_numbers[0]
        elif "tp" in line_lower:
            label_map.setdefault("tp", line_numbers[0])
        elif "entry" in line_lower and "entry" not in label_map:
            label_map["entry"] = line_numbers[0]
        elif "lot" in line_lower and "lot" not in label_map:
            label_map["lot"] = line_numbers[0]

    entry = label_map.get("entry")
    sl = label_map.get("sl")
    lot = label_map.get("lot")

    tp_values: list[float] = []
    for line in text.splitlines():
        line_lower = line.lower()
        if "tp" not in line_lower:
            continue
        for number in NUMBER_PATTERN.findall(line):
            tp_values.append(_to_float(number))

    first_line = text.splitlines()[0] if text.splitlines() else text
    first_line_numbers = [_to_float(match) for match in NUMBER_PATTERN.findall(first_line)]

    if entry is None:
        if len(first_line_numbers) >= 2:
            entry = sum(first_line_numbers[:2]) / 2
        elif first_line_numbers:
            entry = first_line_numbers[0]

    if sl is None and len(numbers) >= 2:
        sl = numbers[1]

    if not tp_values and len(numbers) >= 2:
        tp_values = numbers[1:2]

    return TradeSignal(side=side, symbol=symbol, entry=entry, sl=sl, tp=tp_values or None, lot=lot, raw=text)
