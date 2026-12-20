from dataclasses import dataclass

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.agents.middleware import (
    wrap_model_call,
    ModelRequest,
    ModelResponse
)
from langchain.messages import HumanMessage

from day10.Software_Assist.permissions import UserContext
from day10.Software_Assist.testing_tools import (
    get_failed_tests,
    get_test_details
)

load_dotenv()


@dataclass
class AnalysisContext(UserContext):
    analysis_mode: str


# Initialize both models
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


@wrap_model_call
def select_model(request: ModelRequest, handler) -> ModelResponse:

    mode = request.runtime.context.analysis_mode

    if mode == "advanced":
        selected_model = advanced_model

    else:
        selected_model = standard_model

    print("\n--- MODEL SELECTION ---")
    print("Analysis mode:", mode)
    print("Selected model:", selected_model.model)

    modified_request = request.override(
        model=selected_model
    )

    return handler(modified_request)


agent = create_agent(
    model=standard_model,
    tools=[
        get_failed_tests,
        get_test_details
    ],
    context_schema=AnalysisContext,
    middleware=[select_model],
    system_prompt=(
        "You are a software testing assistant. "
        "Use tools to retrieve actual test results. "
        "Never invent test information. "
        "Distinguish confirmed errors from possible causes."
    )
)


mode = input(
    "Analysis mode (standard/advanced): "
).strip().lower()

if mode not in ["standard", "advanced"]:
    raise ValueError("Invalid analysis mode")


current_context = AnalysisContext(
    user_id="U101",
    analysis_mode=mode
)


question = input("Developer: ").strip()


result = agent.invoke(
    {
        "messages": [HumanMessage(content=question)]
    },
    context=current_context
)


print("\nAgent:", result["messages"][-1].text)
