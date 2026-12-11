from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.tools import tool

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

model_with_tools = model.bind_tools(tools)

question = input("Enter your question: ")
response = model_with_tools.invoke(question)

print("\nResponse type:", type(response).__name__)
print("\nText response:", response.text)
print("\nTool calls:", response.tool_calls)