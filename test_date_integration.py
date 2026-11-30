from ai.memory_extractor import extract_memories

test_messages = [
    "Вчера встретилась с подругой Анной.",
    "Моя собака появилась 01.05.2020.",
    "Анна любит рисовать."
]

print("MindVault Date Integration")
print("==========================")

for message in test_messages:
    memories = extract_memories(message)

    print("--------------------------")
    print("Сообщение:", message)

    for memory in memories:
        print("Воспоминание:", memory["content"])
        print("Категория:", memory["category"])
        print("Дата:", memory["event_date"])