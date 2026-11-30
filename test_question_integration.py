
from services.memory_service import (
    get_or_create_user,
    create_conversation,
    process_user_message
)

username = "test_question_user"

user_id = get_or_create_user(username)
conversation_id = create_conversation(user_id)

result = process_user_message(
    username,
    conversation_id,
    "Софа любит рисовать и играть на гитаре"
)

print("--------------------")
print("Saved memories:", result["saved_count"])
print("Duplicates:", result["duplicate_count"])
print("Extracted:", result["memories"])
print("--------------------")
