
from database.connection import get_db_connection
from services.entity_service import process_memory_entities
from services.memory_service import get_or_create_user


user_id = get_or_create_user("liza")

connection = get_db_connection()
cursor = connection.cursor()

try:
    cursor.execute("""
        SELECT id, content
        FROM memories
        WHERE user_id = %s
        ORDER BY id;
    """, (user_id,))

    memories = cursor.fetchall()

    print("Updating memory entities...")
    print("==========================")

    for memory_id, content in memories:
        process_memory_entities(
            user_id,
            memory_id,
            content
        )

        print("Processed:", memory_id, "-", content)

    print("==========================")
    print("Total processed:", len(memories))

finally:
    cursor.close()
    connection.close()
