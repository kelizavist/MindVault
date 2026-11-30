
from services.search_service import search_memories
from ai.ollama_client import generate_answer
from ai.prompts import SYSTEM_PROMPT


def answer_question(user_id, question):

    # Ищем подходящие воспоминания
    memories = search_memories(
        user_id,
        question,
        limit=5
    )

    if not memories:
        return "Я пока ничего не знаю об этом."

    # Подготавливаем воспоминания вместе с датами
    memories_text = ""

    for memory in memories:

        content = memory["content"]
        category = memory["category"]
        event_date = memory["event_date"]

        if event_date:
            date = event_date.strftime("%Y-%m-%d")
        else:
            date = "Дата неизвестна"

        memories_text += f"""
Воспоминание: {content}
Категория: {category}
Дата: {date}
--------------------
"""

    # Формируем запрос для AI
    prompt = f"""
{SYSTEM_PROMPT}

Ниже представлены сохранённые воспоминания пользователя.

{memories_text}

Вопрос пользователя:
{question}

Правила:
1. Используй только предоставленные воспоминания.
2. Обязательно учитывай даты из поля "Дата".
3. Если дата указана как 2020-05-01, а известно только, что событие
   произошло в мае 2020 года, говори "в мае 2020 года".
4. Не придумывай точные дни, если они неизвестны.
5. Не связывай между собой разные события без оснований.
6. Не используй воспоминания, которые не относятся к вопросу.
7. Если информации недостаточно, честно скажи об этом.

Ответь естественно и понятно.
"""

    answer = generate_answer(prompt)

    return answer
