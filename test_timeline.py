
from services.memory_service import get_or_create_user
from services.timeline_service import get_timeline


def test_timeline():
    username = "liza"

    user_id = get_or_create_user(username)

    timeline = get_timeline(user_id)

    print("MindVault Timeline")
    print("====================")

    if not timeline:
        print("Пока нет воспоминаний с датами.")
        return

    for event in timeline:
        print("--------------------")
        print("Дата:", event["event_date"].strftime("%d.%m.%Y"))
        print("Событие:", event["content"])
        print("Категория:", event["category"])
        print("Важность:", event["importance"])


if __name__ == "__main__":
    test_timeline()
