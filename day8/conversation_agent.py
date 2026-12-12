from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.messages import HumanMessage

load_dotenv()


@tool
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


@tool
def multiply(a: int, b: int) -> int:
    """Multiply two integers."""
    return a * b


model = init_chat_model(
    "gemini-3.5-flash-lite",
    model_provider="google_genai"
)

agent = create_agent(
    model=model,
    tools=[add, multiply],
    system_prompt=(
        "You are a helpful mathematical assistant. "
        "Use tools for calculations."
    )
)

messages = []

while True:
    question = input("\nYou: ").strip()
    
    if question.lower() == "exit":
        break

    if not question:
        continue
    
    messages.append(HumanMessage(content=question))
    
    result = agent.invoke({
        "messages": messages
    })
    
    messages = result["messages"]
    
    print("Agent:", messages[-1].text)