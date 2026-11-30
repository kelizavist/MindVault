
import os
import ollama
from dotenv import load_dotenv

load_dotenv()

OLLAMA_HOST = os.getenv("OLLAMA_HOST")

CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL")
DUPLICATE_MODEL = os.getenv("OLLAMA_DUPLICATE_MODEL")

client = ollama.Client(host=OLLAMA_HOST)

def generate_answer(prompt):
    response = client.chat(
        model=CHAT_MODEL,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return response.message.content

def generate_duplicate_answer(prompt):
    response = client.chat(
        model=DUPLICATE_MODEL,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return response.message.content