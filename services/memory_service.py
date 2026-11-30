from services.relation_service import build_relations_for_memory
from database.connection import get_db_connection
from ai.memory_extractor import extract_memories
from ai.embedding import create_embedding
from services.entity_service import process_memory_entities

def get_or_create_user(username):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO users (username)
            VALUES (%s)
            ON CONFLICT (username)
            DO UPDATE SET username = EXCLUDED.username
            RETURNING id;
        """, (username,))

        user_id = cursor.fetchone()[0]

        connection.commit()

        return user_id

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def create_conversation(user_id, title="Новый разговор"):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO conversations (user_id, title)
            VALUES (%s, %s)
            RETURNING id;
        """, (user_id, title))

        conversation_id = cursor.fetchone()[0]

        connection.commit()

        return conversation_id

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def save_message(conversation_id, role, content):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO messages (
                conversation_id,
                role,
                content
            )
            VALUES (%s, %s, %s)
            RETURNING id;
        """, (conversation_id, role, content))

        message_id = cursor.fetchone()[0]

        connection.commit()

        return message_id

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()



def save_memory(user_id, message_id, memory):
    connection = get_db_connection()
    cursor = None

    try:
        cursor = connection.cursor()

        content = memory["content"]
        category = memory.get("category", "other")
        event_date = memory.get("event_date")
        importance = memory.get("importance", 3)

        # Создаём embedding нового воспоминания
        embedding = create_embedding(content)

        embedding_string = "[" + ",".join(
            str(value) for value in embedding
        ) + "]"

        # Проверяем точные дубликаты
        cursor.execute("""
            SELECT id
            FROM memories
            WHERE user_id = %s
                AND LOWER(TRIM(content)) = LOWER(TRIM(%s))
            LIMIT 1;
        """, (user_id, content))

        if cursor.fetchone():
            return False

        # Проверяем семантические дубликаты

        # Проверяем семантические дубликаты
        cursor.execute("""
            SELECT id, content,
                   embedding <=> %s::vector AS distance
            FROM memories
            WHERE user_id = %s
                AND event_date IS NOT DISTINCT FROM %s
                AND embedding <=> %s::vector < 0.05
            ORDER BY embedding <=> %s::vector
            LIMIT 1;
        """, (
            embedding_string,
            user_id,
            event_date,
            embedding_string,
            embedding_string
        ))

        similar_memory = cursor.fetchone()

        if similar_memory:
            print("Похожее воспоминание уже существует:")
            print(similar_memory[1])
            print("Расстояние:", round(similar_memory[2], 4))
            return False

        # Сохраняем новое воспоминание
        cursor.execute("""
            INSERT INTO memories (
                user_id,
                message_id,
                content,
                category,
                event_date,
                importance,
                embedding
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s::vector);
        """, (
            user_id,
            message_id,
            content,
            category,
            event_date,
            importance,
            embedding_string
        ))

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        if cursor:
            cursor.close()

        connection.close()


def process_user_message(username, conversation_id, text):
    user_id = get_or_create_user(username)

    message_id = save_message(
        conversation_id,
        "user",
        text
    )

    memories = extract_memories(text)

    saved_count = 0
    duplicate_count = 0

    for memory in memories:
        saved = save_memory(user_id, message_id, memory)

        if saved:
            saved_count += 1

            # Получаем ID последнего сохранённого воспоминания
            connection = get_db_connection()
            cursor = connection.cursor()

            cursor.execute("""
                           SELECT id
                           FROM memories
                           WHERE message_id = %s
                           ORDER BY id DESC LIMIT 1;
                           """, (message_id,))

            result = cursor.fetchone()

            cursor.close()
            connection.close()

            if result:
                memory_id = result[0]

                # Автоматически сохраняем сущности
                process_memory_entities(
                    user_id,
                    memory_id,
                    memory["content"]
                )
                # Автоматически создаём связи
                created_relations = build_relations_for_memory(
                    user_id,
                    memory_id
                )

                print("New relations:", created_relations)

        else:
            duplicate_count += 1

    return {
        "message_id": message_id,
        "memories": memories,
        "saved_count": saved_count,
        "duplicate_count": duplicate_count
    }
