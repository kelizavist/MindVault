
from services.memory_service import get_or_create_user
from services.relation_service import (
    build_entity_relations,
    get_memory_relations
)


def test_entity_relations_build():
    user_id = get_or_create_user("liza")

    print("Building entity relations...")

    created = build_entity_relations(user_id)

    print("New relations created:", created)

    relations = get_memory_relations(user_id)

    print("\nAll memory relations:")
    print("Total:", len(relations))

    for relation in relations:
        print("--------------------")
        print("Memory:", relation["source_content"])
        print("Related memory:", relation["target_content"])
        print("Relation type:", relation["relation_type"])


if __name__ == "__main__":
    test_entity_relations_build()
