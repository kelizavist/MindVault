
from database.connection import get_db_connection

connection = get_db_connection()
cursor = connection.cursor()

cursor.execute("""
    SELECT m.id, m.content, e.name, e.entity_type
    FROM memories m
    JOIN memory_entities me ON m.id = me.memory_id
    JOIN entities e ON me.entity_id = e.id
    WHERE m.content = %s;
""", ("Софа любит рисовать и играть на гитаре",))

rows = cursor.fetchall()

for row in rows:
    print("--------------------")
    print("Memory ID:", row[0])
    print("Memory:", row[1])
    print("Entity:", row[2])
    print("Entity type:", row[3])

cursor.close()
connection.close()
