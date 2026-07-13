from app.ai.llm import DialogAgent
from app.ai.system_messages import SYSTEM_MESSAGES
from app.config import DEFAULT_LLM_MODEL

dialog_agent = DialogAgent(
    system_message=SYSTEM_MESSAGES["dialog"],
    model=DEFAULT_LLM_MODEL
)

summary_agent = DialogAgent(
    system_message=SYSTEM_MESSAGES["summary"],
    model=DEFAULT_LLM_MODEL
)

image_prompt_agent = DialogAgent(
    system_message=SYSTEM_MESSAGES["image_prompt"],
    model=DEFAULT_LLM_MODEL
)

title_agent = DialogAgent(
    system_message=SYSTEM_MESSAGES["title"],
    model=DEFAULT_LLM_MODEL
)