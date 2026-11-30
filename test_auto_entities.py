
from services.memory_service import (
    get_or_create_user,
    create_conversation,
    process_user_message
)

username = "test_entities"

user_id = get_or_create_user(username)

conversation_id = create_conversation(
    user_id,
    "Тест автоматических сущностей"
)

result = process_user_message(
    username,
    conversation_id,
    "Сегодня я встретилась с подругой Еленой."
)

print("--------------------")
print("Сохранено воспоминаний:", result["saved_count"])
print("Дубликатов:", result["duplicate_count"])
print("Воспоминания:", result["memories"])
print("--------------------")
print("Тест завершён!")
