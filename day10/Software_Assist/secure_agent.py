
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.messages import HumanMessage

from day10.Software_Assist.database import USERS
from day10.Software_Assist.permissions import UserContext
from day10.Software_Assist.testing_tools import (
    get_failed_tests,
    get_test_details,
    resolve_test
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
        get_failed_tests,
        get_test_details,
        resolve_test
    ],
    context_schema=UserContext,
    system_prompt=(
        "You are a software testing management assistant. "
        "Use tools to retrieve and manage test results. "
        "Only resolve a test when explicitly requested. "
        "Never invent test results or claim an operation "
        "succeeded when the tool returned an error. "
        "Respect access-denied responses."
    )
)


# Simulated authenticated identity.
# Change this value to test different employees.
authenticated_user_id = "U101"

if authenticated_user_id not in USERS:
    raise ValueError("Unknown user")


current_user = UserContext(user_id=authenticated_user_id)

print("Logged in as:", USERS[authenticated_user_id]["name"])

while True:

    question = input("\nEmployee: ").strip()

    if question.lower() == "exit":
        break

    if not question:
        continue

    result = agent.invoke(
        {
            "messages": [HumanMessage(content=question)]
        },
        context=current_user,
        config={"recursion_limit": 15}
    )

    print("\nAgent:", result["messages"][-1].text)
