
from database.connection import get_db_connection
from ai.entity_extractor import extract_entities


def detect_entity_type(name, text):
    text = text.lower()

    animal_words = [
        "собака",
        "собаку",
        "собакой",
        "кот",
        "кота",
        "кошку",
        "кошкой",
        "питомец",
        "животное"
    ]

    for word in animal_words:
        if word in text:
            return "animal"

    return "person"


def get_or_create_entity(user_id, name, entity_type):
    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO entities (user_id, name, entity_type)
            VALUES (%s, %s, %s)
            ON CONFLICT (user_id, name)
            DO UPDATE SET name = EXCLUDED.name
            RETURNING id;
        """, (user_id, name, entity_type))

        entity_id = cursor.fetchone()[0]

        connection.commit()

        return entity_id

    finally:
        cursor.close()
        connection.close()


def link_entity_to_memory(memory_id, entity_id):
    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO memory_entities (memory_id, entity_id)
            VALUES (%s, %s)
            ON CONFLICT (memory_id, entity_id) DO NOTHING;
        """, (memory_id, entity_id))

        connection.commit()

    finally:
        cursor.close()
        connection.close()


def process_memory_entities(user_id, memory_id, memory_text):
    names = extract_entities(memory_text)

    for name in names:
        entity_type = detect_entity_type(name, memory_text)

        entity_id = get_or_create_entity(
            user_id,
            name,
            entity_type
        )

        link_entity_to_memory(memory_id, entity_id)

    return names

def search_memories_by_entity(user_id, query):
    names = extract_entities(query)

    if not names:
        return []

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT DISTINCT
                m.content,
                m.category,
                m.event_date,
                m.importance
            FROM memories m
            JOIN memory_entities me
                ON m.id = me.memory_id
            JOIN entities e
                ON me.entity_id = e.id
            WHERE m.user_id = %s
                AND e.user_id = %s
                AND e.name = ANY(%s)
            ORDER BY m.event_date DESC NULLS LAST;
        """, (user_id, user_id, names))

        results = cursor.fetchall()

        memories = []

        for row in results:
            memories.append({
                "content": row[0],
                "category": row[1],
                "event_date": row[2],
                "importance": row[3]
            })

        return memories

    finally:
        cursor.close()
        connection.close()