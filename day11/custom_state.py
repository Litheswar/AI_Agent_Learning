from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent, AgentState
from langchain.tools import tool, ToolRuntime
from langchain.messages import HumanMessage

load_dotenv()

class TestingState(AgentState):
    project_id: str
    analysis_count: int


@tool 
def get_investigation_progress(runtime: ToolRuntime) -> dict:
    """Retrieve the current test investigation progress."""
    
    project_id = runtime.state["project_id"]
    analysis_count = runtime.state["analysis_count"]
    
    return {
        "project_id": project_id,
        "analyzed_tests": analysis_count
    }
    
    
model = init_chat_model(
    "gemini-3.5-flash-lite",
    model_provider="google_genai",
    temperature=0.2
)


agent = create_agent(
    model=model,
    tools=[get_investigation_progress],
    state_schema=TestingState,
    system_prompt=(
        "You are a software testing assistant. "
        "Use the available tool to retrieve investigation "
        "progress. Never invent progress information."
    )
)


question = input("Developer: ").strip()

result = agent.invoke({
    "messages": [
        HumanMessage(content=question)
    ],
    "project_id": "P101",
    "analysis_count": 3
})


print("\nAgent:", result["messages"][-1].text)

print("\n--- CUSTOM STATE ---")
print("Project:", result["project_id"])
print("Analyzed tests:", result["analysis_count"])
