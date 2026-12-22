from datetime import datetime
from zoneinfo import ZoneInfo

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import GOOGLE_API_KEY, LLM_MODEL
from app.tools.calendar_tools import calendar_tools
from app.agents.prompts import SYSTEM_PROMPT

import json
from langchain_core.messages import ToolMessage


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

    messages = result["messages"]

    tools_executed = []
    data = []
    success = True

    for msg in messages:

        if isinstance(msg, ToolMessage):

            tools_executed.append(msg.name)

            try:
                output = json.loads(msg.content)
            except (ValueError, TypeError):
                output = msg.content

            data.append({
                "tool": msg.name,
                "output": output
            })

            if msg.status == "error":
                success = False

            if isinstance(output, dict):
                if output.get("success") is False:
                    success = False

    final_message = messages[-1].text

    return {
        "success": success,
        "message": final_message,
        "data": data,
        "tools_executed": tools_executed
    }