"""Перевірка формату введених значень (цілісність перевіряє сама БД)."""
import re
import uuid
from datetime import timedelta


def parse_uuid(text: str) -> uuid.UUID:
    try:
        return uuid.UUID(text)
    except ValueError:
        raise ValueError("Очікується UUID виду xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx.") from None


def parse_int(text: str, low: int = -32768, high: int = 32767) -> int:
    if not re.fullmatch(r"-?\d{1,9}", text) or not low <= int(text) <= high:
        raise ValueError(f"Очікується ціле число від {low} до {high}.")
    return int(text)


def parse_duration(text: str) -> timedelta:
    match = re.fullmatch(r"(\d{1,2}):([0-5]\d)", text)
    if not match or int(match[1]) * 60 + int(match[2]) == 0:
        raise ValueError("Тривалість задається як хв:сс, наприклад 3:45.")
    return timedelta(minutes=int(match[1]), seconds=int(match[2]))


def parse_bool(text: str) -> bool:
    answers = {"true": True, "так": True, "1": True,
               "false": False, "ні": False, "0": False}
    if text.lower() not in answers:
        raise ValueError("Введіть True або False.")
    return answers[text.lower()]


def parse_value(column, text: str):
    if not text:
        if column.required:
            raise ValueError(f"Поле «{column.name}» обов'язкове.")
        return None
    if column.kind == "uuid":
        return parse_uuid(text)
    if column.kind == "interval":
        return parse_duration(text)
    if column.kind == "rating":
        return parse_int(text)
    if len(text) > column.max_length:
        raise ValueError(f"Не більше {column.max_length} символів.")
    if column.name == "Пошта" and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", text):
        raise ValueError("Некоректна адреса електронної пошти.")
    return text
