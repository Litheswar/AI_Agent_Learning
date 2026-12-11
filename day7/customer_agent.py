
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.messages import (
    SystemMessage,
    HumanMessage,
    ToolMessage
)
from pydantic import ValidationError

from day6.Practical_Tool_Dev.customer_tools import (
    get_order_status,
    calculate_refund
)

load_dotenv()

model = init_chat_model(
    "gemini-3.5-flash-lite",
    model_provider="google_genai"
)

tools = [
    get_order_status,
    calculate_refund
]

tools_by_name = {
    tool.name: tool for tool in tools
}

model_with_tools = model.bind_tools(tools)

MAX_ITERATIONS = 5

def run_agent(question: str) -> str:

    messages = [
        SystemMessage(content=(
            "You are a customer support assistant. "
            "Use the available tools to retrieve order information. "
            "Never invent order details. "
            "You can calculate refunds but cannot issue them."
        )),
        HumanMessage(content=question)
    ]

    for iteration in range(MAX_ITERATIONS):

        print(f"\nIteration: {iteration + 1}")

        response = model_with_tools.invoke(messages)

        messages.append(response)

        if response.invalid_tool_calls:
            return "The model generated an invalid tool request."

        if not response.tool_calls:
            return response.text

        for tool_call in response.tool_calls:

            tool_name = tool_call["name"]

            print("Selected tool:", tool_name)
            print("Arguments:", tool_call["args"])

            selected_tool = tools_by_name.get(tool_name)

            if selected_tool is None:

                tool_result = ToolMessage(
                    content="Requested tool is unavailable.",
                    tool_call_id=tool_call["id"],
                    status="error"
                )

            else:

                try:
                    tool_result = selected_tool.invoke(tool_call)

                except ValidationError:

                    tool_result = ToolMessage(
                        content="Invalid tool arguments.",
                        tool_call_id=tool_call["id"],
                        status="error"
                    )

            messages.append(tool_result)

            print("Tool result:", tool_result.content)

    return "Execution limit reached. Task could not be completed."

question = input("Enter your question: ").strip()

answer = run_agent(question)

print("\nFinal answer:", answer)