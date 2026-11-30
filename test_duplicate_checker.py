from ai.duplicate_checker import are_duplicates

tests = [
    (
        "Моя собака Марсик появилась 1 мая 2020 года",
        "У меня появилась собака Марсик 1 мая 2020 года",
        True
    ),
    (
        "Сегодня я встретилась с преподавателем",
        "Сегодня я встретилась с подругой Анной",
        False
    ),
    (
        "Я начала изучать китайский язык в ноябре 2020 года",
        "В ноябре 2020 года я начала учить китайский",
        True
    ),
    (
        "Я посетила музей науки",
        "Я купила новую книгу",
        False
    )
]

for first, second, expected in tests:
    result = are_duplicates(first, second)

    print("--------------------")
    print("Первое:", first)
    print("Второе:", second)
    print("Результат:", result)
    print("Ожидалось:", expected)
    print("Тест:", "ПРОЙДЕН" if result == expected else "ОШИБКА")

print("--------------------")