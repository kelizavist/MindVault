
import json
import re

from ai.ollama_client import client, CHAT_MODEL


def extract_relation(first_memory, second_memory):

    prompt = f"""
Ты — система анализа связей между воспоминаниями.

Проанализируй два воспоминания.

Первое:
{first_memory}

Второе:
{second_memory}

Определи наиболее подходящий тип связи.

Возможные типы:

- same_entity
- knows
- likes
- owns
- happened_at
- related_to
- none

Правила:

1. same_entity — оба воспоминания относятся к одному
   человеку, животному или объекту.

2. knows — один человек знаком с другим.

3. likes — человек любит что-либо.

4. owns — человек владеет животным или предметом.

5. happened_at — событие произошло в определённом месте
   или времени.

6. related_to — воспоминания имеют конкретную смысловую связь,
   но не подходят под остальные типы.

7. Не придумывай отношения.

8. Если связи нет, используй none.

9. Верни только JSON.

Примеры:

Первое: У пользователя появилась собака Марсик.
Второе: Моя собака Марсик появилась 1 мая 2020 года.
Ответ: {{"relation": "same_entity"}}

Первое: Анна любит рисовать.
Второе: Пользователь встретилась с подругой Анной.
Ответ: {{"relation": "same_entity"}}

Первое: Пользователь купила книгу.
Второе: Пользователь встретилась с преподавателем.
Ответ: {{"relation": "none"}}

Формат ответа:

{{
    "relation": "same_entity",
    "description": "Оба воспоминания относятся к Марсику"
}}
"""

    response = client.chat(
        model=CHAT_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    answer = response.message.content.strip()

    answer = answer.replace("```json", "")
    answer = answer.replace("```", "")
    answer = answer.strip()

    match = re.search(r"\{.*\}", answer, re.DOTALL)

    if not match:
        return None

    try:
        result = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None

    allowed_relations = [
        "same_entity",
        "knows",
        "likes",
        "owns",
        "happened_at",
        "related_to",
        "none"
    ]

    relation = result.get("relation")

    if relation not in allowed_relations:
        return None

    if relation == "none":
        return None

    return {
        "relation": relation,
        "description": result.get("description", "")
    }
