
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from services.memory_management_service import (
    get_all_memories,
    delete_memory
)

from services.memory_service import (
    get_or_create_user,
    create_conversation,
    process_user_message,
    save_message
)

from services.answer_service import answer_question
from database.connection import get_db_connection


app = FastAPI(
    title="MindVault API",
    description="Personal AI Memory Assistant",
    version="1.0.0"
)


class ChatRequest(BaseModel):
    username: str = "liza"
    message: str
    conversation_id: Optional[int] = None


class ChatResponse(BaseModel):
    answer: str
    conversation_id: int
    saved_memories: int


@app.get("/")
def home():
    return {
        "message": "Welcome to MindVault API!",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    try:
        # Получаем пользователя
        user_id = get_or_create_user(request.username)

        # Создаём новый разговор, если его ещё нет
        conversation_id = request.conversation_id

        if conversation_id is None:
            conversation_id = create_conversation(
                user_id,
                "Разговор с MindVault"
            )
        else:
            # Проверяем, что разговор принадлежит пользователю
            connection = get_db_connection()

            try:
                cursor = connection.cursor()

                cursor.execute("""
                    SELECT id
                    FROM conversations
                    WHERE id = %s AND user_id = %s;
                """, (conversation_id, user_id))

                conversation = cursor.fetchone()

                if not conversation:
                    raise HTTPException(
                        status_code=404,
                        detail="Conversation not found"
                    )

            finally:
                cursor.close()
                connection.close()

        # Сохраняем сообщение и извлекаем воспоминания
        result = process_user_message(
            request.username,
            conversation_id,
            request.message
        )

        # Получаем ответ от AI
        answer = answer_question(
            user_id,
            request.message
        )

        # Сохраняем ответ ассистента
        save_message(
            conversation_id,
            "assistant",
            answer
        )

        return {
            "answer": answer,
            "conversation_id": conversation_id,
            "saved_memories": result["saved_count"]
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@app.get("/memories")
def get_memories(
    username: str = "liza",
    category: Optional[str] = None
):
    try:
        user_id = get_or_create_user(username)
        memories = get_all_memories(user_id, category)

        result = []

        for memory in memories:
            result.append({
                "id": memory["id"],
                "content": memory["content"],
                "category": memory["category"],
                "event_date": (
                    memory["event_date"].strftime("%d.%m.%Y")
                    if memory["event_date"] else None
                ),
                "importance": memory["importance"]
            })

        return {
            "total": len(result),
            "memories": result
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/memories/{memory_id}")
def remove_memory(memory_id: int, username: str = "liza"):
    try:
        user_id = get_or_create_user(username)

        deleted = delete_memory(user_id, memory_id)

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Memory not found"
            )

        return {
            "message": "Memory deleted successfully",
            "memory_id": memory_id
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))