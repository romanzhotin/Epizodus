import logging
from typing import List, Dict, Optional
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from app.config import OPENROUTER_API_KEY, DEFAULT_LLM_BASE_URL

logger = logging.getLogger(__name__)


class DialogAgent:
    def __init__(self, system_message: str, model: str, temperature: float = 0.7, base_url: str = DEFAULT_LLM_BASE_URL):
        self.system_message = system_message
        self.model = model
        self.temperature = temperature
        self.base_url = base_url

        if not OPENROUTER_API_KEY:
            raise ValueError("OPENROUTER_API_KEY не задан")

        self.llm = ChatOpenAI(
            model=self.model,
            temperature=self.temperature,
            api_key=OPENROUTER_API_KEY,
            base_url=self.base_url
        )

    def chat(self, user_input: str, history: Optional[List[Dict]] = None) -> str:
        messages = [SystemMessage(content=self.system_message)]
        if history:
            for msg in history:
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                else:
                    messages.append(AIMessage(content=msg["content"]))
        messages.append(HumanMessage(content=user_input))

        try:
            response = self.llm.invoke(messages)
            return response.content
        except Exception as e:
            logger.error(f"Ошибка в LLM: {e}")
            return "Извини, я временно не могу ответить. Попробуй отправить своё сообщение позже"
