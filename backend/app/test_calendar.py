from app.agents.calendar_agent import run_agent

result = run_agent(
    "Find three available 30 minute meeting slots tomorrow."
)

for message in result["messages"]:
    print(type(message).__name__)
    print(message.content)
    print("-------------------")