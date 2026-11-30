
import os
import ollama

from dotenv import load_dotenv

load_dotenv()


EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL")

client = ollama.Client(
    host=os.getenv("OLLAMA_HOST")
)


def create_embedding(text):
    response = client.embeddings(
        model=EMBED_MODEL,
        prompt=text
    )

    return response["embedding"]


def test_embedding():
    try:
        text = "Сегодня я познакомилась с новой подругой."

        embedding = create_embedding(text)

        print("Embedding created successfully!")
        print("Vector size:", len(embedding))
        print("First 5 values:", embedding[:5])

    except Exception as e:
        print("Embedding error:", e)


if __name__ == "__main__":
    test_embedding()
