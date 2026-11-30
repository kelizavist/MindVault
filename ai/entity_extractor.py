
import re
import pymorphy3


morph = pymorphy3.MorphAnalyzer()


name_exceptions = {
    # Анна
    "анне": "Анна",
    "анну": "Анна",
    "анны": "Анна",
    "анней": "Анна",

    # Марсик
    "марсика": "Марсик",
    "марсику": "Марсик",
    "марсиком": "Марсик",
    "марсике": "Марсик",

    # Софа и Софья — одна сущность
    "софа": "Софа",
    "софой": "Софа",
    "софе": "Софа",
    "софу": "Софа",
    "софья": "Софа",
    "софьи": "Софа",
    "софью": "Софа",
    "софьей": "Софа",
    "софия": "Софа",
    "софии": "Софа",
    "софию": "Софа",
    "софией": "Софа"
}


def extract_entities(text):

    names = re.findall(r"\b[А-ЯЁ][а-яё]+\b", text)

    ignored = [
        "У",
        "Пользователь",
        "Моя",
        "Мой",
        "Сегодня",
        "Вчера",
        "Позавчера",
        "Я",
        "Любимая",
        "Любимый",
        "Любимое",
        "Любимые"
    ]

    result = []

    for name in names:

        if name in ignored:
            continue

        normal_name = name_exceptions.get(name.lower())

        if normal_name is None:
            parsed = morph.parse(name)[0]
            normal_name = parsed.normal_form.capitalize()

        result.append(normal_name)

    return list(dict.fromkeys(result))
