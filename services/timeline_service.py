
from database.connection import get_db_connection


def get_timeline(user_id):
    connection = get_db_connection()
    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                content,
                category,
                event_date,
                importance
            FROM memories
            WHERE user_id = %s
                AND event_date IS NOT NULL
            ORDER BY event_date ASC;
        """, (user_id,))

        results = cursor.fetchall()

        timeline = []

        for row in results:
            timeline.append({
                "content": row[0],
                "category": row[1],
                "event_date": row[2],
                "importance": row[3]
            })

        return timeline

    finally:
        if cursor:
            cursor.close()

        connection.close()
