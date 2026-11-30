
from ai.memory_extractor import extract_memories


def test_extractor():

    test_messages = [
        "Сегодня познакомилась с девушкой по имени Мария.",
        "Что ты помнишь о моей подруге?",
        "Анна любит рисовать.",
        "Привет! Как дела?",
        "В следующем году планирую поступить в университет."
    ]

    for message in test_messages:
        print("\n------------------------------")
        print("Сообщение:", message)

        memories = extract_memories(message)

        print("Извлечённые воспоминания:")

        if not memories:
            print("Ничего не сохранено.")
        else:
            for memory in memories:
                print("Факт:", memory["content"])
                print("Категория:", memory["category"])
                print("Важность:", memory["importance"])


if __name__ == "__main__":
    test_extractor()
