
from database.connection import get_db_connection
from services.entity_service import search_memories_by_entity

connection = get_db_connection()
cursor = connection.cursor()

cursor.execute("SELECT id FROM users WHERE username = %s", ("test_question_user",))
user_id = cursor.fetchone()[0]

cursor.close()
connection.close()

results = search_memories_by_entity(user_id, "Софа")

print("Memories about Sofia:")
print("--------------------")

for memory in results:
    print(memory)
    print("--------------------")

print("Total:", len(results))
