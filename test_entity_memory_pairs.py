
from services.memory_service import get_or_create_user
from services.relation_service import get_entity_memory_pairs

def test_entity_memory_pairs():
    user_id = get_or_create_user("liza")

    pairs = get_entity_memory_pairs(user_id)

    print("Entity memory pairs:")
    print("Total:", len(pairs))

    for pair in pairs:
        print("--------------------")
        print("Entity:", pair["entity"])
        print("First:", pair["first_content"])
        print("Second:", pair["second_content"])


if __name__ == "__main__":
    test_entity_memory_pairs()
