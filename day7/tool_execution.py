
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain.messages import HumanMessage, ToolMessage

load_dotenv()


@tool
def add(a: int, b: int) -> int:
    """Add two integers and return their sum."""
    return a + b


@tool
def multiply(a: int, b: int) -> int:
    """Multiply two integers and return their product."""
    return a * b


model = init_chat_model(
    "gemini-3.5-flash-lite",
    model_provider="google_genai"
)

tools = [add, multiply]

tools_by_name = {
    tool.name: tool for tool in tools
}

model_with_tools = model.bind_tools(tools)

question = input("Enter your question: ")

messages = [HumanMessage(content=question)]


# Step 1: Generate tool calls
response = model_with_tools.invoke(messages)

messages.append(response)

print("\nGenerated tool calls:", response.tool_calls)


# Step 2: Execute requested tools - For Understanding
# for tool_call in response.tool_calls:

#     tool_name = tool_call["name"]

#     selected_tool = tools_by_name[tool_name]

#     result = selected_tool.invoke(tool_call["args"])

#     print("Tool result:", result)

#     tool_message = ToolMessage(
#         content=str(result),
#         tool_call_id=tool_call["id"],
#         name=tool_name
#     )

#     messages.append(tool_message)


# Real world implementation
for tool_call in response.tool_calls:

    selected_tool = tools_by_name[tool_call["name"]]

    tool_message = selected_tool.invoke(tool_call)

    messages.append(tool_message)


# Step 3: Generate final response
if response.tool_calls:
    final_response = model.invoke(messages)
    messages.append(final_response)
else:
    final_response = response


print("\nFinal answer:", final_response.text)
print("\nConversation History: ", type(messages).__name__)
print(messages)