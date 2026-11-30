from services.memory_service import get_or_create_user
from services.entity_service import search_memories_by_entity

username = "liza"

user_id = get_or_create_user(username)

questions = [
    "Что я помню об Анне?",
    "Расскажи о Марсике"
]

for question in questions:
    print("--------------------")
    print("Вопрос:", question)

    memories = search_memories_by_entity(
        user_id,
        question
    )

    if memories:
        for memory in memories:
            print("Воспоминание:", memory["content"])
            print("Категория:", memory["category"])
            print("Дата:", memory["event_date"])
    else:
        print("Воспоминаний не найдено")

print("--------------------")
print("Тест завершён!")