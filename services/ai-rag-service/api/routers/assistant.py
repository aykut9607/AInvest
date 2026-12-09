import logging

from fastapi import APIRouter, Depends

from adapters.gateway import UserData
from api.deps import get_chat_model, get_tools_enabled, get_tools_model, get_user_data
from core.config import get_settings
from schemas.assistant import AskRequest, AskResponse
from services.assistant import ask

router = APIRouter(tags=["assistant"])
log = logging.getLogger("ai.assistant")


@router.post("/ai/assistant/ask", response_model=AskResponse)
def assistant_ask(
    request: AskRequest,
    data: UserData = Depends(get_user_data),
    router_llm=Depends(get_chat_model),
    tools_llm=Depends(get_tools_model),
    tools_enabled: bool = Depends(get_tools_enabled),
) -> AskResponse:
    mode = request.mode or get_settings().assistant_mode
    if mode == "tools" and not tools_enabled:
        # the client cannot make the server load the 8B tools model: ignored, not an error, so the web's mode switch
        # keeps working; the response's "mode" says what actually ran
        log.info("tools mode requested but ASSISTANT_TOOLS_ENABLED is off, answering in router mode")
        mode = "router"
    return ask(request.question, "tools" if mode == "tools" else "router", data, router_llm, tools_llm)
