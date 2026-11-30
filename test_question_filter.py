
from ai.memory_extractor import is_question_without_facts


tests = [
    "Что ты помнишь о Софе?",
    "Как зовут кота Софы?",
    "Расскажи о Марсике",
    "Софа любит рисовать",
    "Знаешь, Софа купила кота?",
    "Сегодня встретилась с Анной"
]

for text in tests:
    print("--------------------")
    print("Text:", text)
    print("Is question:", is_question_without_facts(text))
