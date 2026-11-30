
import re
from datetime import date, timedelta
from calendar import monthrange


MONTHS = {
    "января": 1,
    "февраля": 2,
    "марта": 3,
    "апреля": 4,
    "мая": 5,
    "июня": 6,
    "июля": 7,
    "августа": 8,
    "сентября": 9,
    "октября": 10,
    "ноября": 11,
    "декабря": 12
}


def extract_event_date(text):
    text = text.lower()
    today = date.today()

    # Сегодня
    if "сегодня" in text:
        return today

    # Позавчера
    if "позавчера" in text:
        return today - timedelta(days=2)

    # Вчера
    if re.search(r"\bвчера\b", text):
        return today - timedelta(days=1)

    # N дней назад
    match = re.search(r"(\d+)\s+дн(?:я|ей)?\s+назад", text)

    if match:
        days = int(match.group(1))
        return today - timedelta(days=days)

    # Дата в формате 25.11.2026
    match = re.search(
        r"\b(\d{1,2})[./](\d{1,2})[./](\d{4})\b",
        text
    )

    if match:
        day, month, year = map(int, match.groups())

        try:
            return date(year, month, day)
        except ValueError:
            return None

    # Дата в формате 2026-11-25
    match = re.search(
        r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b",
        text
    )

    if match:
        year, month, day = map(int, match.groups())

        try:
            return date(year, month, day)
        except ValueError:
            return None

    # Например: 15 мая 2025 года
    match = re.search(
        r"\b(\d{1,2})\s+"
        r"(января|февраля|марта|апреля|мая|июня|"
        r"июля|августа|сентября|октября|ноября|декабря)"
        r"\s+(\d{4})",
        text
    )

    if match:
        day = int(match.group(1))
        month = MONTHS[match.group(2)]
        year = int(match.group(3))

        try:
            return date(year, month, day)
        except ValueError:
            return None

    # Например: в мае 2025 года
    match = re.search(
        r"\b(?:в|за|с)\s+"
        r"(январе|феврале|марте|апреле|мае|июне|"
        r"июле|августе|сентябре|октябре|ноябре|декабре)"
        r"\s+(\d{4})",
        text
    )

    if match:
        month_names = {
            "январе": 1,
            "феврале": 2,
            "марте": 3,
            "апреле": 4,
            "мае": 5,
            "июне": 6,
            "июле": 7,
            "августе": 8,
            "сентябре": 9,
            "октябре": 10,
            "ноябре": 11,
            "декабре": 12
        }

        month = month_names[match.group(1)]
        year = int(match.group(2))

        return date(year, month, 1)

    # Если дату определить не удалось
    return None
