
from database.connection import get_db_connection
from services.memory_service import get_or_create_user


def test_entity_relations():
    user_id = get_or_create_user("liza")

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT
                e.name,
                COUNT(DISTINCT me.memory_id)
            FROM entities e
            JOIN memory_entities me
                ON e.id = me.entity_id
            WHERE e.user_id = %s
            GROUP BY e.id, e.name
            ORDER BY COUNT(DISTINCT me.memory_id) DESC;
        """, (user_id,))

        results = cursor.fetchall()

        print("Entities and their memories:")
        print("--------------------")

        for name, count in results:
            print("Entity:", name)
            print("Memories:", count)
            print("--------------------")

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    test_entity_relations()
