
from database.connection import get_db_connection


def create_tables():
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        # Users
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username VARCHAR(100) UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Conversations
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(id)
                    ON DELETE CASCADE,
                title VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Messages
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id SERIAL PRIMARY KEY,
                conversation_id INTEGER
                    REFERENCES conversations(id)
                    ON DELETE CASCADE,
                role VARCHAR(20) NOT NULL
                    CHECK (role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # People
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS people (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(id)
                    ON DELETE CASCADE,
                name VARCHAR(255) NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Events
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(id)
                    ON DELETE CASCADE,
                title VARCHAR(255) NOT NULL,
                description TEXT,
                event_date TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Memories
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(id)
                    ON DELETE CASCADE,
                message_id INTEGER REFERENCES messages(id)
                    ON DELETE SET NULL,
                content TEXT NOT NULL,
                category VARCHAR(100),
                event_date TIMESTAMP,
                importance INTEGER DEFAULT 3
                    CHECK (importance BETWEEN 1 AND 5),
                embedding VECTOR(768),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Memory relations
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS memory_relations (
                id SERIAL PRIMARY KEY,
                source_memory_id INTEGER REFERENCES memories(id)
                    ON DELETE CASCADE,
                target_memory_id INTEGER REFERENCES memories(id)
                    ON DELETE CASCADE,
                relation_type VARCHAR(100) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (
                    source_memory_id,
                    target_memory_id,
                    relation_type
                )
            );
        """)

        # Indexes
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_memories_user
            ON memories(user_id);
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_memories_date
            ON memories(event_date);
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_conversation
            ON messages(conversation_id);
        """)

        connection.commit()

        print("MindVault database initialized successfully!")

    except Exception as e:
        if connection:
            connection.rollback()

        print("Database initialization error:", e)
        raise

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


if __name__ == "__main__":
    create_tables()
