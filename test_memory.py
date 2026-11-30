
from services.memory_service import (
    get_or_create_user,
    create_conversation,
    process_user_message
)


def test_memory():

    username = "liza"

    # Создаём пользователя
    user_id = get_or_create_user(username)

    print("User ID:", user_id)

    # Создаём разговор
    conversation_id = create_conversation(
        user_id,
        "Мои воспоминания"
    )

    print("Conversation ID:", conversation_id)

    # Тестовое сообщение
    text = (
        "Сегодня встретилась с подругой Анной. "
        "Мы познакомились в университете в сентябре 2024 года. "
        "Она очень любит рисовать."
    )

    result = process_user_message(
        username,
        conversation_id,
        text
    )

    print("\nMessage saved!")
    print("Saved memories:", result["saved_count"])

    for memory in result["memories"]:
        print("--------------------")
        print(memory["content"])


if __name__ == "__main__":
    test_memory()
