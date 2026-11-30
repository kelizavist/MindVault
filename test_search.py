
from services.memory_service import get_or_create_user
from services.search_service import search_memories


def test_search():
    username = "liza"
    user_id = get_or_create_user(username)

    queries = [
        "Расскажи мне о моей подруге",
        "Что любит Анна?",
        "Как зовут мою собаку?",
        "Когда у меня появилась собака?",
        "Что я делала вчера?",
        "Где я была вчера?"
    ]

    for query in queries:
        memories = search_memories(user_id, query)

        print("\n====================")
        print("Search query:", query)
        print("Found memories:", len(memories))

        for memory in memories:
            print("--------------------")
            print("Content:", memory["content"])
            print("Category:", memory["category"])
            print("Distance:", round(memory["distance"], 4))


if __name__ == "__main__":
    test_search()
