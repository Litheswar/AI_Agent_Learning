from dotenv import load_dotenv
from time import perf_counter

from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.messages import (
    HumanMessage,
    AIMessage,
    ToolMessage
)
from langgraph.errors import GraphRecursionError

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
        "Use tools to retrieve test results. "
        "Never invent test information."
    )
)


def inspect_execution(messages):

    model_calls = 0
    tool_requests = 0
    tool_results = 0
    total_tokens = 0

    for message in messages:

        if isinstance(message, HumanMessage):
            print("\n[USER]")
            print(message.content)

        elif isinstance(message, AIMessage):
            model_calls += 1
            print(f"\n[MODEL CALL {model_calls}]")

            if message.usage_metadata:
                total_tokens += message.usage_metadata.get(
                    "total_tokens", 0
                )

            if message.tool_calls:
                for call in message.tool_calls:
                    tool_requests += 1

                    print("Tool:", call["name"])
                    print("Arguments:", call["args"])
                    print("Call ID:", call["id"])

            else:
                print("Response:", message.text)

        elif isinstance(message, ToolMessage):
            tool_results += 1

            print("\n[TOOL RESULT]")
            print("Tool:", message.name)
            print("Call ID:", message.tool_call_id)
            print("Result:", message.content)

    print("\n--- EXECUTION SUMMARY ---")
    print("Model calls:", model_calls)
    print("Tool requests:", tool_requests)
    print("Tool results:", tool_results)
    print("Reported tokens:", total_tokens)


question = input("Developer: ").strip()

start_time = perf_counter()

try:

    result = agent.invoke(
        {
            "messages": [
                HumanMessage(content=question)
            ]
        },
        config={"recursion_limit": 15}
    )

    end_time = perf_counter()

    inspect_execution(result["messages"])

    print(
        "Execution time:",
        round(end_time - start_time, 2),
        "seconds"
    )

except GraphRecursionError:

    print("Agent stopped: Execution limit reached.")
