
from ai.embedding import create_embedding
from database.connection import get_db_connection

texts = [
    "У пользователя появилась собака Марсик",
    "Моя собака появилась 2020-05-01",
    "Моя собака Марсик появилась 1 мая 2020 года",
    "У пользователя впервые появилась собака по имени Марсик"
]


embeddings = [create_embedding(text) for text in texts]

connection = get_db_connection()
cursor = connection.cursor()

try:
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            embedding = "[" + ",".join(
                str(value) for value in embeddings[i]
            ) + "]"

            cursor.execute("""
                SELECT %s::vector <=> %s::vector;
            """, (
                embedding,
                "[" + ",".join(str(value) for value in embeddings[j]) + "]"
            ))

            distance = cursor.fetchone()[0]

            print("--------------------")
            print("Первое:", texts[i])
            print("Второе:", texts[j])
            print("Расстояние:", round(distance, 4))

finally:
    cursor.close()
    connection.close()
