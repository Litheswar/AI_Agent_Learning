
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.messages import HumanMessage

from day8.Software_Testing_Agent.testing_tools import (
    get_test_summary,
    get_failed_tests,
    get_test_details
)

load_dotenv()


model = init_chat_model(
    "gemini-3.5-flash-lite",
    model_provider="google_genai",
    temperature=0.2
)


agent = create_agent(
    model=model,
    tools=[
        get_test_summary,
        get_failed_tests,
        get_test_details
    ],
    system_prompt=(
        "You are a software testing assistant. "
        "Use the available tools to analyze test results. "
        "Never invent test results or error details. "
        "Suggest possible fixes for failed tests. "
        "Clearly distinguish confirmed errors from possible causes. "
        "Explain your findings in simple terms."
    )
)


messages = []

while True:

    question = input("\nDeveloper: ").strip()

    if question.lower() == "exit":
        break

    if not question:
        continue

    messages.append(HumanMessage(content=question))

    result = agent.invoke({
        "messages": messages
    })

    messages = result["messages"]

    print("\nAgent:", messages[-1].text)
