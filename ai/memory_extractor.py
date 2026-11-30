
import json
import re
from ai.ollama_client import client, CHAT_MODEL
from datetime import date
from ai.date_parser import extract_event_date


def is_question_without_facts(text):
    text = text.lower().strip()

    question_patterns = [
        r"^что ты помнишь",
        r"^что ты знаешь",
        r"^как зовут",
        r"^кто такая",
        r"^кто такой",
        r"^расскажи о",
        r"^расскажи про",
        r"^что известно о",
        r"^помнишь ли ты",
        r"^какой у меня",
        r"^какая у меня",
        r"^сколько лет",
        r"^где находится"
    ]

    for pattern in question_patterns:
        if re.search(pattern, text):
            return True

    return False

def extract_memories(text):
    if not text or not text.strip():
        return []

    # Не сохраняем обычные вопросы пользователя
    if is_question_without_facts(text):
        return []

    prompt = f"""
Ты — система извлечения долгосрочных воспоминаний для MindVault.

Проанализируй сообщение пользователя и выдели только реальные
факты о его жизни, людях, событиях, предпочтениях и планах.

ВАЖНО:
- Вопросы пользователя НЕ являются воспоминаниями.
- Просьбы, команды, приветствия и обычные разговорные фразы
  НЕ являются воспоминаниями.
- Не сохраняй информацию о том, что пользователь что-то спрашивает.
- Не придумывай факты.
- Если в сообщении нет полезной информации, верни [].
- Если в сообщении есть и вопрос, и реальный факт,
  сохрани только реальный факт.

Примеры:

Сообщение: "Сегодня встретилась с подругой Анной"
Ответ:
[
    {{
        "content": "Пользователь встретилась с подругой Анной",
        "category": "event",
        "event_date": null,
        "importance": 3
    }}
]

Сообщение: "Что ты помнишь о моей подруге?"
Ответ: []

Сообщение: "Анна любит рисовать"
Ответ:
[
    {{
        "content": "Анна любит рисовать",
        "category": "preference",
        "event_date": null,
        "importance": 3
    }}
]

Сообщение: "Привет! Как дела?"
Ответ: []

Categories:
- person — информация о человеке: имя, знакомство, отношения,
  личные качества, факты о знакомых и родственниках.
- event — произошедшее событие: встреча, поездка, знакомство,
  появление питомца, праздник, посещение места.
- preference — предпочтения: любимая еда, музыка, хобби,
  интересы, то, что нравится или не нравится.
- achievement — достижения: окончание школы, получение награды,
  успешная сдача экзамена, завершение проекта.
- plan — планы на будущее: поступление, поездка, покупка,
  изучение чего-либо.
- other — полезные факты, которые не подходят под остальные категории.

ВАЖНО:
- "У меня появилась собака" — event.
- "Мою собаку зовут Марсик" — person.
- "Я люблю собак" — preference.
- "Я закончила школу" — achievement.
- "Я планирую поступить в университет" — plan.
- "Я познакомилась с Анной" — event.
- "Анна любит рисовать" — preference.

Выбирай категорию по смыслу всего воспоминания,
а не только по отдельным словам.

Дата должна быть в формате YYYY-MM-DD или null.
Важность — целое число от 1 до 5.

Верни ТОЛЬКО JSON-массив без пояснений и Markdown.

Сообщение пользователя:
{text}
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
    answer = answer.replace("```", "").strip()

    match = re.search(r"\[.*\]", answer, re.DOTALL)

    if not match:
        print("AI response:", answer)
        raise ValueError("AI did not return a JSON array")

    try:
        memories = json.loads(match.group(0))

    except json.JSONDecodeError:
        print("AI response:", answer)
        raise ValueError("AI returned invalid JSON")

    if not isinstance(memories, list):
        raise ValueError("AI returned an invalid memory format")

    valid_memories = []

    allowed_categories = [
        "person",
        "event",
        "preference",
        "achievement",
        "plan",
        "other"
    ]

    for memory in memories:
        if not isinstance(memory, dict):
            continue

        content = memory.get("content")

        if not isinstance(content, str) or not content.strip():
            continue

        category = memory.get("category", "other")

        if category not in allowed_categories:
            category = "other"

        importance = memory.get("importance", 3)

        try:
            importance = int(importance)
        except (ValueError, TypeError):
            importance = 3

        importance = max(1, min(5, importance))

        event_date = memory.get("event_date")

        # Проверяем корректность даты от AI
        if event_date:
            try:
                event_date = date.fromisoformat(str(event_date)).isoformat()
            except (ValueError, TypeError):
                event_date = None

        # Если AI не вернул корректную дату,
        # используем собственный парсер
        if event_date is None:
            parsed_date = extract_event_date(text)

            if parsed_date:
                event_date = parsed_date.isoformat()

        # Если нейросеть не определила дату, пробуем найти её самостоятельно
        if not event_date:
            event_date = extract_event_date(text)

        valid_memories.append({
            "content": content.strip(),
            "category": category,
            "event_date": event_date,
            "importance": importance
        })

    return valid_memories
