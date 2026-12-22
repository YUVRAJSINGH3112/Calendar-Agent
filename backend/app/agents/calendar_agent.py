from datetime import datetime
from zoneinfo import ZoneInfo

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import GOOGLE_API_KEY, LLM_MODEL
from app.tools.calendar_tools import calendar_tools
from app.agents.prompts import SYSTEM_PROMPT


model = ChatGoogleGenerativeAI(
    model=LLM_MODEL,
    google_api_key=GOOGLE_API_KEY,
    temperature=0
)


agent = create_agent(
    model=model,
    tools=calendar_tools,
    system_prompt=SYSTEM_PROMPT
)


def run_agent(
    message: str,
    timezone: str = "Asia/Kolkata"
) -> dict:

    current_time = datetime.now(
        ZoneInfo(timezone)
    ).isoformat()

    result = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": (
                    f"Current time: {current_time}\n"
                    f"Timezone: {timezone}\n"
                    f"User request: {message}"
                )
            }
        ]
    })

    return result