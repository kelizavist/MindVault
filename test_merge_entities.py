
from database.connection import get_db_connection
from services.memory_service import get_or_create_user


user_id = get_or_create_user("liza")

connection = get_db_connection()
cursor = connection.cursor()

try:
    cursor.execute("""
        SELECT id
        FROM entities
        WHERE user_id = %s AND name = 'Софа';
    """, (user_id,))

    sofa = cursor.fetchone()

    cursor.execute("""
        SELECT id
        FROM entities
        WHERE user_id = %s AND name = 'София';
    """, (user_id,))

    sofia = cursor.fetchone()

    if sofa and sofia:
        sofa_id = sofa[0]
        sofia_id = sofia[0]

        # Переносим связи на сущность Софа
        cursor.execute("""
            INSERT INTO memory_entities (memory_id, entity_id)
            SELECT memory_id, %s
            FROM memory_entities
            WHERE entity_id = %s
            ON CONFLICT (memory_id, entity_id) DO NOTHING;
        """, (sofa_id, sofia_id))

        # Удаляем старые связи
        cursor.execute("""
            DELETE FROM memory_entities
            WHERE entity_id = %s;
        """, (sofia_id,))

        # Удаляем дублирующую сущность
        cursor.execute("""
            DELETE FROM entities
            WHERE id = %s AND user_id = %s;
        """, (sofia_id, user_id))

        print("Entities merged successfully!")

    else:
        print("No duplicate entities found.")

    connection.commit()

except Exception as error:
    connection.rollback()
    print("Error:", error)

finally:
    cursor.close()
    connection.close()
