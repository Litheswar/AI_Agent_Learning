from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import HumanMessage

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

agent = create_agent(
    model=model,
    tools=[add, multiply],
    system_prompt=(
        "You are a mathematical assistant. "
        "Use the available tools for calculations."
    )
)

question = input("Enter your question: ").strip()

result = agent.invoke({
        "messages": [HumanMessage(content=question)]
    })

print("\nFinal answer:", result["messages"][-1].text)