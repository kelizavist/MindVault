
from services.memory_service import get_or_create_user

from services.relation_service import (
    build_memory_relations,
    get_memory_relations
)


def test_relations():

    username = "liza"

    user_id = get_or_create_user(username)

    # Создаём связи
    created = build_memory_relations(user_id)

    print("New relations created:", created)

    # Получаем все связи
    relations = get_memory_relations(user_id)

    print("\nMemory relations:")
    print("Total:", len(relations))

    for relation in relations:

        print("--------------------")

        print(
            "Memory:",
            relation["source_content"]
        )

        print(
            "Related memory:",
            relation["target_content"]
        )

        print(
            "Relation type:",
            relation["relation_type"]
        )


if __name__ == "__main__":
    test_relations()
