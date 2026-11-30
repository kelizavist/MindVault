
import os
import psycopg2

from dotenv import load_dotenv

load_dotenv()


def get_db_connection():
    connection = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    return connection


def test_connection():
    connection = None

    try:
        connection = get_db_connection()

        cursor = connection.cursor()
        cursor.execute("SELECT version();")

        version = cursor.fetchone()[0]

        print("PostgreSQL connection successful!")
        print(version)

        cursor.close()

    except Exception as e:
        print("Database connection error:", e)

    finally:
        if connection:
            connection.close()


if __name__ == "__main__":
    test_connection()
