from ai.ollama_client import generate_answer

prompt = """
Ответь на вопрос одним предложением.

Вопрос: Почему важно сохранять воспоминания?
"""

answer = generate_answer(prompt)

print("--------------------")
print("Ответ Qwen 3:4B:")
print(answer)
print("--------------------")