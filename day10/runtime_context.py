from dataclasses import dataclass
from dotenv import load_dotenv

from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.tools import tool, ToolRuntime
from langchain.messages import HumanMessage

load_dotenv()

TEST_DATABASE = {
    "U101": {
        "project": "E-commerce",
        "total_tests": 20,
        "failed_tests": 3
    },
    "U102": {
        "project": "Banking",
        "total_tests": 50,
        "failed_tests": 8
    }
}


@dataclass 
class UserContext:
    user_id: str

@tool
def get_test_summary(runtime: ToolRuntime[UserContext]) -> dict:
    """Retrieve the current user's project test summary."""
    
    user_id = runtime.context.user_id
    data = TEST_DATABASE.get(user_id)
    
    if data is None:
        return {
            "success": False,
            "error": "USER_NOT_FOUND"
        }
        
    return {
        "success": True,
        **data
    }
    
model = init_chat_model(
    "gemini-3.5-flash-lite",
    model_provider="google_genai",
    temperature=0.2
)


agent = create_agent(
    model=model,
    tools=[get_test_summary],
    context_schema=UserContext,
    system_prompt=(
        "You are a software testing assistant. "
        "Use the available tool to retrieve the current "
        "user's test summary. Never invent test results."
    )
)

current_user = UserContext(user_id="U101")
question = input("Developer: ").strip()

result = agent.invoke(
    {
        "messages": [HumanMessage(content=question)]
    },
    context = current_user
)


print("\nAgent:", result["messages"][-1].text)