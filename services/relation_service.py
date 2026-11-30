
from database.connection import get_db_connection

from ai.relation_extractor import extract_relation

def build_memory_relations(user_id):

    connection = get_db_connection()
    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, content
            FROM memories
            WHERE user_id = %s
            ORDER BY id;
        """, (user_id,))

        memories = cursor.fetchall()

        cursor.execute("""
            DELETE FROM memory_relations
            WHERE source_memory_id IN (
                SELECT id FROM memories WHERE user_id = %s
            );
        """, (user_id,))

        connection.commit()

        created = 0

        for i in range(len(memories)):

            for j in range(i + 1, len(memories)):

                first_id, first_content = memories[i]
                second_id, second_content = memories[j]

                relation = extract_relation(
                    first_content,
                    second_content
                )

                if relation is None:
                    continue

                cursor.execute("""
                    INSERT INTO memory_relations (
                        source_memory_id,
                        target_memory_id,
                        relation_type
                    )
                    VALUES (%s, %s, %s)
                    ON CONFLICT DO NOTHING;
                """, (
                    first_id,
                    second_id,
                    relation["relation"]
                ))

                if cursor.rowcount > 0:
                    created += 1

        connection.commit()

        return created

    except Exception:
        connection.rollback()
        raise

    finally:
        if cursor:
            cursor.close()

        connection.close()



def get_memory_relations(user_id):

    connection = get_db_connection()
    cursor = None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                first.id,
                first.content,
                second.id,
                second.content,
                relations.relation_type
            FROM memory_relations relations
            JOIN memories first
                ON relations.source_memory_id = first.id
            JOIN memories second
                ON relations.target_memory_id = second.id
            WHERE first.user_id = %s
                AND second.user_id = %s
            ORDER BY first.id, second.id;
        """, (user_id, user_id))

        results = cursor.fetchall()

        relations = []

        for row in results:
            relations.append({
                "source_id": row[0],
                "source_content": row[1],
                "target_id": row[2],
                "target_content": row[3],
                "relation_type": row[4]
            })

        return relations

    finally:
        if cursor:
            cursor.close()

        connection.close()

def get_entity_memory_pairs(user_id):
            connection = get_db_connection()
            cursor = None

            try:
                cursor = connection.cursor()

                cursor.execute("""
                               SELECT DISTINCT m1.id,
                                               m1.content,
                                               m2.id,
                                               m2.content,
                                               e.name
                               FROM memory_entities me1
                                        JOIN memory_entities me2
                                             ON me1.entity_id = me2.entity_id
                                        JOIN entities e
                                             ON me1.entity_id = e.id
                                        JOIN memories m1
                                             ON me1.memory_id = m1.id
                                        JOIN memories m2
                                             ON me2.memory_id = m2.id
                               WHERE e.user_id = %s
                                 AND m1.user_id = %s
                                 AND m2.user_id = %s
                                 AND m1.id < m2.id
                               ORDER BY m1.id, m2.id;
                               """, (user_id, user_id, user_id))

                results = cursor.fetchall()

                pairs = []

                for row in results:
                    pairs.append({
                        "first_id": row[0],
                        "first_content": row[1],
                        "second_id": row[2],
                        "second_content": row[3],
                        "entity": row[4]
                    })

                return pairs

            finally:
                if cursor:
                    cursor.close()

                connection.close()




def build_entity_relations(user_id):
    pairs = get_entity_memory_pairs(user_id)

    connection = get_db_connection()
    cursor = None

    try:
        cursor = connection.cursor()

        created = 0

        for pair in pairs:
            relation = extract_relation(
                pair["first_content"],
                pair["second_content"]
            )

            if relation is None:
                continue

            cursor.execute("""
                DELETE FROM memory_relations
                WHERE source_memory_id = %s
                    AND target_memory_id = %s;
            """, (
                pair["first_id"],
                pair["second_id"]
            ))

            cursor.execute("""
                INSERT INTO memory_relations (
                    source_memory_id,
                    target_memory_id,
                    relation_type
                )
                VALUES (%s, %s, %s)
                ON CONFLICT DO NOTHING;
            """, (
                pair["first_id"],
                pair["second_id"],
                relation["relation"]
            ))

            if cursor.rowcount > 0:
                created += 1

        connection.commit()

        return created

    except Exception:
        connection.rollback()
        raise

    finally:
        if cursor:
            cursor.close()

        connection.close()



def build_relations_for_memory(user_id, memory_id):
    connection = get_db_connection()
    cursor = None

    try:
        cursor = connection.cursor()

        # Находим воспоминания с общими сущностями
        cursor.execute("""
            SELECT DISTINCT
                m1.id,
                m1.content,
                m2.id,
                m2.content
            FROM memory_entities me1
            JOIN memory_entities me2
                ON me1.entity_id = me2.entity_id
            JOIN memories m1
                ON me1.memory_id = m1.id
            JOIN memories m2
                ON me2.memory_id = m2.id
            WHERE m1.user_id = %s
                AND m2.user_id = %s
                AND m1.id < m2.id
                AND (m1.id = %s OR m2.id = %s);
        """, (user_id, user_id, memory_id, memory_id))

        pairs = cursor.fetchall()

        created = 0

        for pair in pairs:
            first_id = pair[0]
            first_content = pair[1]
            second_id = pair[2]
            second_content = pair[3]

            relation = extract_relation(
                first_content,
                second_content
            )

            if relation is None:
                continue

            # Удаляем старую связь между этой парой
            cursor.execute("""
                DELETE FROM memory_relations
                WHERE source_memory_id = %s
                    AND target_memory_id = %s;
            """, (first_id, second_id))

            # Сохраняем новую связь
            cursor.execute("""
                INSERT INTO memory_relations (
                    source_memory_id,
                    target_memory_id,
                    relation_type
                )
                VALUES (%s, %s, %s)
                ON CONFLICT DO NOTHING;
            """, (
                first_id,
                second_id,
                relation["relation"]
            ))

            if cursor.rowcount > 0:
                created += 1

        connection.commit()

        return created

    except Exception:
        connection.rollback()
        raise

    finally:
        if cursor:
            cursor.close()

        connection.close()
