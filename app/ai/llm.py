import logging
from typing import List, Dict, Optional
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from app.config import OPENROUTER_API_KEY

logger = logging.getLogger(__name__)


class DialogAgent:
    def __init__(self, system_message: str, model: str, temperature: float = 0.7):
        self.system_message = system_message
        self.model = model
        self.temperature = temperature

    def chat(self, user_input: str, history: Optional[List[Dict]] = None) -> str:
        messages = [SystemMessage(content=self.system_message)]
        if history:
            for msg in history:
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                else:
                    messages.append(AIMessage(content=msg["content"]))
        messages.append(HumanMessage(content=user_input))

        if not OPENROUTER_API_KEY:
            logger.error("OPENROUTER_API_KEY не задан в переменных окружения")
            return "Извини, я временно не могу ответить. Попробуй отправить своё сообщение позже"

        llm = ChatOpenAI(
            model=self.model,
            temperature=self.temperature,
            api_key=OPENROUTER_API_KEY,
            base_url="https://openrouter.ai/api/v1"
        )

        try:
            response = llm.invoke(messages)
            return response.content
        except Exception as e:
            logger.error(f"Ошибка в LLM: {e}")
            return "Извини, я временно не могу ответить. Попробуй отправить своё сообщение позже"
