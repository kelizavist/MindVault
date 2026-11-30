
from database.connection import get_db_connection
from services.memory_service import get_or_create_user


user_id = get_or_create_user("liza")

connection = get_db_connection()
cursor = connection.cursor()

try:
    query = """
        SELECT
            m.id,
            m.content,
            m.category,
            m.event_date,
            e.name
        FROM memories m
        LEFT JOIN memory_entities me
            ON m.id = me.memory_id
        LEFT JOIN entities e
            ON me.entity_id = e.id
        WHERE m.user_id = %s
          AND (
              m.content ILIKE '%%Соф%%'
              OR m.content ILIKE '%%Мурзик%%'
          )
        ORDER BY m.id;
    """

    cursor.execute(query, (user_id,))
    results = cursor.fetchall()

    print("MEMORIES ABOUT SOFA")
    print("===================")

    for row in results:
        print("-------------------")
        print("ID:", row[0])
        print("Content:", row[1])
        print("Category:", row[2])
        print("Date:", row[3])
        print("Entity:", row[4])

finally:
    cursor.close()
    connection.close()
