
from services.memory_service import get_or_create_user
from services.memory_management_service import delete_memory


def test_delete_memory():
    username = "liza"
    user_id = get_or_create_user(username)

    print("MindVault - Delete Memory")
    print("=========================")

    memory_id = int(input("Введите ID воспоминания для удаления: "))

    confirm = input("Вы уверены, что хотите удалить это воспоминание? (да/нет): ")

    if confirm.lower() == "да":
        result = delete_memory(user_id, memory_id)

        if result:
            print("Воспоминание успешно удалено!")
        else:
            print("Воспоминание не найдено.")
    else:
        print("Удаление отменено.")


if __name__ == "__main__":
    test_delete_memory()
