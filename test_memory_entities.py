
from ai.entity_extractor import extract_entities

texts = [
    "Сегодня встретилась с подругой Анной",
    "Я позвонила Анне",
    "Я увидела Анну",
    "У меня появилась собака Марсик",
    "Я гуляла с Марсиком",
    "Я купила корм для Марсика"
]

for text in texts:
    print("--------------------")
    print("Текст:", text)
    print("Имена:", extract_entities(text))
