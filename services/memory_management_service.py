
from database.connection import get_db_connection



def get_all_memories(user_id, category=None):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        if category and category.lower() not in ("all", "все категории"):
            cursor.execute("""
                SELECT
                    id,
                    content,
                    category,
                    event_date,
                    importance,
                    created_at
                FROM memories
                WHERE user_id = %s AND category = %s
                ORDER BY created_at DESC;
            """, (user_id, category))
        else:
            cursor.execute("""
                SELECT
                    id,
                    content,
                    category,
                    event_date,
                    importance,
                    created_at
                FROM memories
                WHERE user_id = %s
                ORDER BY created_at DESC;
            """, (user_id,))

        results = cursor.fetchall()

        memories = []

        for row in results:
            memories.append({
                "id": row[0],
                "content": row[1],
                "category": row[2],
                "event_date": row[3],
                "importance": row[4],
                "created_at": row[5]
            })

        return memories

    finally:
        cursor.close()
        connection.close()


def delete_memory(user_id, memory_id):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM memories
            WHERE id = %s AND user_id = %s;
        """, (memory_id, user_id))

        deleted = cursor.rowcount > 0

        connection.commit()

        return deleted

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
