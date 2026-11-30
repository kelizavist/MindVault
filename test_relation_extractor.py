
from ai.relation_extractor import extract_relation


tests = [
    (
        "У пользователя появилась собака Марсик",
        "Моя собака Марсик появилась 1 мая 2020 года"
    ),
    (
        "Сегодня встретилась с подругой Анной",
        "Анна любит рисовать"
    ),
    (
        "Пользователь купила книгу",
        "Пользователь встретилась с преподавателем"
    )
]


for first, second in tests:

    print("--------------------")

    print("Первое:", first)
    print("Второе:", second)

    result = extract_relation(first, second)

    print("Результат:", result)
