
from database.connection import get_db_connection
from ai.embedding import create_embedding
from ai.query_analyzer import analyze_query
from services.entity_service import search_memories_by_entity


def search_memories(user_id, query, limit=5):
    # Сначала ищем воспоминания по именам
    entity_memories = search_memories_by_entity(
        user_id,
        query
    )

    if entity_memories:
        return entity_memories[:limit]
    connection = get_db_connection()
    cursor = None

    try:
        cursor = connection.cursor()

        # Анализируем поисковый запрос
        query_info = analyze_query(query)

        event_date = query_info["event_date"]
        asks_about_events = query_info["asks_about_events"]

        # Если вопрос содержит конкретную дату
        if event_date and asks_about_events:
            cursor.execute("""
                SELECT
                    content,
                    category,
                    event_date,
                    importance,
                    0.0 AS distance
                FROM memories
                WHERE user_id = %s
                    AND event_date >= %s
                    AND event_date < %s + INTERVAL '1 day'
                ORDER BY importance DESC
                LIMIT %s;
            """, (
                user_id,
                event_date,
                event_date,
                limit
            ))

            results = cursor.fetchall()

            memories = []

            for row in results:
                memories.append({
                    "content": row[0],
                    "category": row[1],
                    "event_date": row[2],
                    "importance": row[3],
                    "distance": row[4]
                })

            return memories

        # Обычный семантический поиск
        embedding = create_embedding(query)

        embedding_string = "[" + ",".join(
            str(value) for value in embedding
        ) + "]"

        cursor.execute("""
            SELECT
                content,
                category,
                event_date,
                importance,
                embedding <=> %s::vector AS distance
            FROM memories
            WHERE user_id = %s
                AND embedding <=> %s::vector < 0.23
            ORDER BY embedding <=> %s::vector
            LIMIT %s;
        """, (
            embedding_string,
            user_id,
            embedding_string,
            embedding_string,
            limit
        ))

        results = cursor.fetchall()

        memories = []

        for row in results:
            memories.append({
                "content": row[0],
                "category": row[1],
                "event_date": row[2],
                "importance": row[3],
                "distance": row[4]
            })

        return memories

    finally:
        if cursor:
            cursor.close()

        connection.close()
