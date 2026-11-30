
from services.memory_service import get_or_create_user
from services.memory_management_service import get_all_memories


username = "liza"

user_id = get_or_create_user(username)

memories = get_all_memories(user_id)

print("MindVault - My Memories")
print("=======================")

print("Total memories:", len(memories))

for memory in memories:
    print("-----------------------")
    print("ID:", memory["id"])
    print("Content:", memory["content"])
    print("Category:", memory["category"])
    print("Date:", memory["event_date"])
    print("Importance:", memory["importance"])
