
from services.memory_service import (
    get_or_create_user,
    create_conversation,
    process_user_message
)
from database.connection import get_db_connection


def test_date_saving():
    username = "liza"

    user_id = get_or_create_user(username)
    conversation_id = create_conversation(
        user_id,
        "Тест сохранения даты"
    )

    message = "Анна любит рисовать"

    print("MindVault Date Saving")
    print("=====================")

    result = process_user_message(
        username,
        conversation_id,
        message
    )

    print("Сообщение:", message)
    print("Сохранено воспоминаний:", result["saved_count"])

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT content, category, event_date
        FROM memories
        WHERE user_id = %s
        ORDER BY id DESC
        LIMIT 1;
    """, (user_id,))

    memory = cursor.fetchone()

    if memory:
        print("---------------------")
        print("Воспоминание:", memory[0])
        print("Категория:", memory[1])
        print("Дата в PostgreSQL:", memory[2])
    else:
        print("Воспоминание не найдено.")

    cursor.close()
    connection.close()


if __name__ == "__main__":
    test_date_saving()
