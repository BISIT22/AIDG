from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
import pandas as pd

from chat_operator.query_interpreter import answer_question
from enterprise_hangar.rbac import AuthUser, require_roles
from shared_kernel.chat_history_store import append_chat_message, list_chat_history
from shared_kernel.contracts import ChatRequest, ChatResponse, ChatMessage
from shared_kernel.session_store import get_session

router = APIRouter(tags=["chat"])


@router.post("/chat/{session_id}", response_model=ChatResponse)
async def chat_with_data(session_id: str, payload: ChatRequest, user: AuthUser = Depends(require_roles('analyst', 'manager', 'admin'))) -> ChatResponse:
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")

    try:
        if session.uploaded_asset.detected_format == "csv":
            dataframe = pd.read_csv(session.uploaded_asset.saved_path, encoding=session.uploaded_asset.encoding or "utf-8")
        else:
            dataframe = pd.read_excel(session.uploaded_asset.saved_path)
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Не удалось открыть данные для чата") from exc

    history = payload.history or list_chat_history(session_id)
    answer = answer_question(payload.question, dataframe, history)
    user_message = ChatMessage(role='user', content=payload.question)
    assistant_message = ChatMessage(role='assistant', content=answer.answer)
    append_chat_message(session_id, user_message)
    append_chat_message(session_id, assistant_message)
    return ChatResponse(
        answer=answer.answer,
        chart_payload=answer.chart_payload,
        history=history + [user_message, assistant_message],
    )
