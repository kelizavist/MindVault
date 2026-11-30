
from datetime import date, timedelta

from ai.date_parser import extract_event_date


def test_date_parser():

    today = date.today()

    test_messages = [
        "Сегодня я познакомилась с Марией.",
        "Вчера я ходила в кино.",
        "Позавчера встретилась с Анной.",
        "Это произошло 5 дней назад.",
        "Моя собака появилась 01.05.2020.",
        "Я познакомилась с подругой 15 мая 2025 года.",
        "В мае 2025 года я закончила школу.",
        "Анна любит рисовать."
    ]

    print("MindVault Date Parser")
    print("=====================")

    for message in test_messages:
        result = extract_event_date(message)

        print("---------------------")
        print("Сообщение:", message)
        print("Дата:", result)


if __name__ == "__main__":
    test_date_parser()
