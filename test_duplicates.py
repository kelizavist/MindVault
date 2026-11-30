
from services.memory_service import (
    get_or_create_user,
    create_conversation,
    process_user_message
)

print("MindVault - Semantic Duplicate Test")
print("===================================")

username = "liza"

user_id = get_or_create_user(username)

conversation_id = create_conversation(
    user_id,
    "Duplicate Test"
)

# Первое сообщение
print("\nПервое сообщение:")

first = process_user_message(
    username,
    conversation_id,
    "Вчера я впервые посетила музей науки."
)

print("Извлечённые воспоминания:", first["memories"])
print("Сохранено:", first["saved_count"])
print("Дубликатов:", first["duplicate_count"])

# Повторное сообщение с другой формулировкой
print("\nПовторное сообщение:")

second = process_user_message(
    username,
    conversation_id,
    "Вчера я впервые посетил музей науки."
)

print("Извлечённые воспоминания:", second["memories"])
print("Сохранено:", second["saved_count"])
print("Дубликатов:", second["duplicate_count"])


# Проверяем другое событие за ту же дату
print("\nПроверка другого события:")

third = process_user_message(
    username,
    conversation_id,
    "Вчера я встретилась с преподавателем."
)

print("Извлечённые воспоминания:", third["memories"])
print("Сохранено:", third["saved_count"])
print("Дубликатов:", third["duplicate_count"])



# Проверяем повторное сообщение о собаке
print("\nПроверка воспоминания о собаке:")

fourth = process_user_message(
    username,
    conversation_id,
    "Моя собака Марсик появилась 1 мая 2020 года."
)

print("Извлечённые воспоминания:", fourth["memories"])
print("Сохранено:", fourth["saved_count"])
print("Дубликатов:", fourth["duplicate_count"])


# Проверяем повторное сообщение о Марсике
print("\nПовторная проверка Марсика:")

fifth = process_user_message(
    username,
    conversation_id,
    "Моя собака Марсик появилась 1 мая 2020 года."
)

print("Извлечённые воспоминания:", fifth["memories"])
print("Сохранено:", fifth["saved_count"])
print("Дубликатов:", fifth["duplicate_count"])
