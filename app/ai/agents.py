from app.ai.llm import DialogAgent
from app.ai.system_messages import SYSTEM_MESSAGES

dialog_agent = DialogAgent(
    system_message=SYSTEM_MESSAGES["dialog"],
    model="google/gemma-4-31b-it:free"
)