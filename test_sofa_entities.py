
from database.connection import get_db_connection
from services.memory_service import get_or_create_user


user_id = get_or_create_user("liza")

connection = get_db_connection()
cursor = connection.cursor()

try:
    print("ALL ENTITIES")
    print("===================")

    cursor.execute("""
        SELECT id, name, entity_type
        FROM entities
        WHERE user_id = %s
        ORDER BY id;
    """, (user_id,))

    for row in cursor.fetchall():
        print(row)

    print("\nMEMORY ENTITY LINKS")
    print("===================")

    cursor.execute("""
        SELECT
            me.memory_id,
            e.name,
            e.entity_type
        FROM memory_entities me
        JOIN entities e ON me.entity_id = e.id
        JOIN memories m ON me.memory_id = m.id
        WHERE m.user_id = %s
        ORDER BY me.memory_id;
    """, (user_id,))

    for row in cursor.fetchall():
        print(row)

finally:
    cursor.close()
    connection.close()
