
from ai.ollama_client import client

from numpy import dot
from numpy.linalg import norm


def create_bge_embedding(text):
    response = client.embeddings(
        model="bge-m3",
        prompt=text
    )

    return response["embedding"]


def similarity(text1, text2):
    embedding1 = create_bge_embedding(text1)
    embedding2 = create_bge_embedding(text2)

    return dot(embedding1, embedding2) / (
        norm(embedding1) * norm(embedding2)
    )


tests = [
    (
        "Одинаковое событие: собака",
        "У пользователя появилась собака Марсик",
        "Моя собака Марсик появилась 1 мая 2020 года"
    ),
    (
        "Одинаковое достижение: китайский",
        "Пользователь начал изучать китайский язык",
        "В ноябре 2020 года пользователь начала изучать китайский"
    ),
    (
        "Одинаковое событие: музей",
        "Пользователь впервые посетил музей науки",
        "Пользователь впервые посетила музей науки"
    ),
    (
        "Разные факты: Анна",
        "Анна любит рисовать",
        "Сегодня встретилась с подругой Анной"
    ),
    (
        "Разные события",
        "Пользователь посетила музей науки",
        "Пользователь встретилась с преподавателем"
    ),
    (
        "Разные факты: собака и преподаватель",
        "У пользователя появилась собака Марсик",
        "Пользователь встретилась с преподавателем"
    )
]


for name, text1, text2 in tests:
    result = similarity(text1, text2)

    print("--------------------")
    print(name)
    print("Сходство:", round(result, 4))
