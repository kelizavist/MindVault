from ai.query_analyzer import analyze_query

questions = [
    "Что я делала вчера?",
    "Где я была вчера?",
    "Что произошло вчера?",
    "Что я помню об Анне?",
]

for question in questions:
    print("--------------------")
    print("Вопрос:", question)

    result = analyze_query(question)

    print("Дата:", result["event_date"])
    print("Вопрос о событиях:", result["asks_about_events"])

print("--------------------")