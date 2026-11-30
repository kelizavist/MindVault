
from services.entity_service import process_memory_entities
from database.connection import get_db_connection


connection = get_db_connection()
cursor = connection.cursor()

cursor.execute("""
    SELECT id, user_id, content
    FROM memories
    WHERE user_id IS NOT NULL
    ORDER BY id;
""")

memories = cursor.fetchall()

cursor.close()
connection.close()

for memory in memories:
    memory_id = memory[0]
    user_id = memory[1]
    content = memory[2]

    names = process_memory_entities(
        user_id,
        memory_id,
        content
    )

    print("--------------------")
    print("Воспоминание:", content)
    print("Найденные сущности:", names)

print("\nОбработка завершена!")
