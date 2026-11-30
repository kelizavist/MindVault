from services.memory_service import get_or_create_user
from services.search_service import search_memories

username = "liza"
user_id = get_or_create_user(username)

questions = [
    "Что я помню об Анне?",
    "Расскажи о Марсике",
    "Что я делала вчера?",
    "Что я люблю?"
]

for question in questions:
    print("--------------------")
    print("Вопрос:", question)

    memories = search_memories(user_id, question)

    if memories:
        for memory in memories:
            print("Воспоминание:", memory["content"])
    else:
        print("Ничего не найдено")

print("--------------------")
print("Тест завершён!")