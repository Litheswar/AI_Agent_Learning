from dotenv import load_dotenv

from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.agents.middleware import (
    wrap_model_call,
    ModelRequest,
    ModelResponse
)
from langchain.messages import HumanMessage

from day10.Software_Assist.database import USERS
from day10.Software_Assist.permissions import UserContext
from day10.Software_Assist.testing_tools import (
    get_failed_tests,
    get_test_details,
    resolve_test
)


load_dotenv()

@wrap_model_call
def filter_tools(request: ModelRequest, handler) -> ModelResponse:
    user_id = request.runtime.context.user_id
    user = USERS.get(user_id)
    
    if user is None:
        allowed_tools = []
        
    elif user["role"] in ["admin", "developer"]:
        allowed_tools = request.tools
        
    elif user["role"] == "viewer":
        allowed_tools = [
            tool for tool in request.tools
            if tool.name in ["get_failed_tests", "get_test_details"]
        ]
        
    else:
        allowed_tools = []
        
    print("\n--- TOOL SELECTION ---")
    print("User:", user_id)
    print("Available tools:", [tool.name for tool in allowed_tools])
    
    
    modified_request = request.override(tools=allowed_tools)
    
    return handler(modified_request)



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
    middleware=[filter_tools],
    system_prompt=(
        "You are a software testing assistant. "
        "Use the available tools to retrieve test results. "
        "Only resolve tests when explicitly requested. "
        "Never invent results or claim an operation "
        "succeeded without confirmation from a tool."
    )
)


# Simulated authenticated user
current_user = UserContext(user_id="U104")


question = input("Employee: ").strip()


result = agent.invoke(
    {
        "messages": [HumanMessage(content=question)]
    },
    context=current_user
)


print("\nAgent:", result["messages"][-1].text)
