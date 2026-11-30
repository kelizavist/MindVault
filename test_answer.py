
from services.memory_service import get_or_create_user
from services.answer_service import answer_question


def test_answer():

    username = "liza"

    user_id = get_or_create_user(username)

    question = "Что ты знаешь о моей собаке?"

    answer = answer_question(
        user_id,
        question
    )

    print("Question:", question)
    print("--------------------")
    print("MindVault:")
    print(answer)


if __name__ == "__main__":
    test_answer()
