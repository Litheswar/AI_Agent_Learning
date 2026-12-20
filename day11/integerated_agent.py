from dataclasses import dataclass
from dotenv import load_dotenv

from langchain.chat_models import init_chat_model
from langchain.agents import create_agent, AgentState
from langchain.tools import tool, ToolRuntime
from langchain.messages import HumanMessage

from langchain.agents.middleware import (
    wrap_model_call,
    ModelRequest,
    ModelResponse
)

from day10.Software_Assist.database import USERS
from day10.Software_Assist.permissions import UserContext, has_permission
from day10.Software_Assist.testing_tools import (
    get_failed_tests,
    get_test_details,
    resolve_test
)

load_dotenv()


# ==========================================
# 1. CONTEXT SCHEMA
# ==========================================

@dataclass
class AnalysisContext(UserContext):
    analysis_mode: str


# ==========================================
# 2. STATE SCHEMA
# ==========================================

class TestingState(AgentState):
    project_id: str
    analysis_count: int


# ==========================================
# 3. CUSTOM TOOL USING STATE AND CONTEXT
# ==========================================

@tool
def get_investigation_progress(runtime: ToolRuntime[AnalysisContext]) -> dict:
    """Retrieve the current project's investigation progress."""

    # Access runtime context
    user_id = runtime.context.user_id

    # Access agent state
    project_id = runtime.state["project_id"]
    analysis_count = runtime.state["analysis_count"]

    # Authorization check
    if not has_permission(user_id, project_id, "read"):
        return {
            "success": False,
            "error": "ACCESS_DENIED"
        }

    return {
        "success": True,
        "user_id": user_id,
        "project_id": project_id,
        "analyzed_tests": analysis_count
    }


# ==========================================
# 4. INITIALIZE MODELS
# ==========================================

standard_model = init_chat_model(
    "gemini-3.5-flash-lite",
    model_provider="google_genai",
    temperature=0.2
)

advanced_model = init_chat_model(
    "gemini-2.5-pro",
    model_provider="google_genai",
    temperature=0.2
)


# ==========================================
# 5. DYNAMIC TOOL SELECTION
# ==========================================

@wrap_model_call
def filter_tools(request: ModelRequest,handler) -> ModelResponse:

    user_id = request.runtime.context.user_id

    user = USERS.get(user_id)

    if user is None:
        allowed_tools = []

    elif user["role"] in ["admin", "developer"]:
        allowed_tools = request.tools

    elif user["role"] == "viewer":
        allowed_tools = [
            tool for tool in request.tools
            if tool.name in [
                "get_failed_tests",
                "get_test_details",
                "get_investigation_progress"
            ]
        ]

    else:
        allowed_tools = []

    print("\n--- DYNAMIC TOOL SELECTION ---")
    print("User:", user_id)
    print("Available tools:", [tool.name for tool in allowed_tools])

    modified_request = request.override(
        tools=allowed_tools
    )

    return handler(modified_request)


# ==========================================
# 6. DYNAMIC MODEL SELECTION
# ==========================================

@wrap_model_call
def select_model(request: ModelRequest,handler) -> ModelResponse:

    mode = request.runtime.context.analysis_mode

    if mode == "advanced":
        selected_model = advanced_model
    else:
        selected_model = standard_model

    print("\n--- DYNAMIC MODEL SELECTION ---")
    print("Analysis mode:", mode)
    print("Selected model:", selected_model.model)

    modified_request = request.override(
        model=selected_model
    )

    return handler(modified_request)


# ==========================================
# 7. CREATE THE AGENT
# ==========================================

agent = create_agent(
    model=standard_model,
    tools=[
        get_failed_tests,
        get_test_details,
        resolve_test,
        get_investigation_progress
    ],
    context_schema=AnalysisContext,
    state_schema=TestingState,
    middleware=[
        filter_tools,
        select_model
    ],
    system_prompt=(
        "You are a software testing management assistant. "
        "Use tools to retrieve actual test information. "
        "Use get_investigation_progress when asked about "
        "the current investigation progress. "
        "Only resolve tests when explicitly requested. "
        "Never invent test results. "
        "Never claim an operation succeeded without "
        "confirmation from a tool. "
        "Respect access-denied responses."
    )
)


# ==========================================
# 8. APPLICATION
# ==========================================

def main():

    # Simulated authenticated user
    authenticated_user_id = "U104"

    user = USERS.get(authenticated_user_id)

    if user is None:
        raise ValueError("Unknown user")

    print("Logged in as:", user["name"])
    print("Role:", user["role"])

    mode = input(
        "\nAnalysis mode (standard/advanced): "
    ).strip().lower()

    if mode not in ["standard", "advanced"]:
        raise ValueError("Invalid analysis mode")

    project_id = "P101"

    if not has_permission(
        authenticated_user_id,
        project_id,
        "read"
    ):
        raise PermissionError("Project access denied")

    question = input("\nEmployee: ").strip()

    if not question:
        raise ValueError("Question cannot be empty")


    # Create context object
    current_context = AnalysisContext(
        user_id=authenticated_user_id,
        analysis_mode=mode
    )


    # Create initial state dictionary
    current_state = TestingState(
        messages=[
            HumanMessage(content=question)
        ],
        project_id=project_id,
        analysis_count=3
    )


    # Invoke the agent
    result = agent.invoke(
        current_state,
        context=current_context,
        config={
            "recursion_limit": 15
        }
    )


    # Display final response
    print("\n--- AGENT RESPONSE ---")
    print(result["messages"][-1].text)


    # Display final custom state
    print("\n--- FINAL AGENT STATE ---")
    print("Project ID:", result["project_id"])
    print("Analysis count:", result["analysis_count"])
    print("Total messages:", len(result["messages"]))


if __name__ == "__main__":
    main()
