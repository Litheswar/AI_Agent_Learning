# Day 11 — Custom Agent State & Dynamic Selection

**Professional AI Agent Engineering | Phase 2 — LangChain Agents**

This reference connects Day 11 Parts 1–3 with Day 10 runtime context and authorization. The example is a software testing management assistant.

## Contents

1. [Core concepts](#1-core-concepts)
2. [Architecture and ownership](#2-architecture-and-ownership)
3. [State and context](#3-state-and-context)
4. [Middleware and dynamic selection](#4-middleware-and-dynamic-selection)
5. [Integrated implementation](#5-integrated-implementation)
6. [Execution trace and component outputs](#6-execution-trace-and-component-outputs)
7. [Testing and limitations](#7-testing-and-limitations)
8. [Revision checklist](#8-revision-checklist)

## 1. Core concepts

| Concept | Definition / purpose |
|---|---|
| Agent | Application execution coordinator combining model calls, tools and state. |
| Model (LLM) | Generates natural-language responses or structured tool requests; does not execute Python tools. |
| Tool | Callable Python operation with a name, description and argument schema. |
| State | Working information maintained by the graph during execution. |
| AgentState | Built-in TypedDict-based agent state schema, including messages. |
| Custom state | Additional fields extending AgentState, such as project_id and analysis_count. |
| Runtime context | Application-provided information for an invocation, such as authenticated identity and configuration. |
| ToolRuntime | Framework-injected object providing a tool access to state, context and other execution information. |
| Middleware | Custom logic running at defined points in agent execution. |
| ModelRequest | Framework object describing an upcoming model call. |
| ModelResponse | Framework result of the model-call process. |
| Dynamic tool selection | Choosing which registered tool definitions are offered to the model for a call. |
| Dynamic model selection | Choosing which configured model handles a call. |

## 2. Architecture and ownership

```mermaid
flowchart TD
    A[Python application] --> I[agent.invoke]
    A --> S0[Initial state dictionary]
    A --> C[Context object]
    S0 --> I
    C --> I
    subgraph E[Agent execution: LangChain and LangGraph]
      I --> S[Graph-managed state]
      I --> R[Runtime context]
      S --> Q[ModelRequest]
      R --> Q
      Q --> F[filter_tools middleware]
      F --> M[select_model middleware]
      M --> L[Selected LLM]
      L --> D{Tool requests?}
      D -->|Yes| T[Tool execution machinery]
      S --> TR[Injected ToolRuntime]
      R --> TR
      TR --> T
      T --> P[Python tool and authorization]
      P --> O[ToolMessage]
      O --> S
      D -->|No| Z[Final state]
    end
    Z --> A2[Application extracts final answer]
```

This is a logical execution diagram, not literal Python object nesting. The LLM may run remotely. AIMessage responses are recorded in state before routing to tools or finishing; the diagram simplifies those update edges.

### Who manages which component?

| Responsibility | Owner |
|---|---|
| Receive request, supply initial state and trusted identity | Application |
| Configure models, tools, schemas and middleware | Application using create_agent |
| Coordinate execution and routing | LangChain agent / LangGraph engine |
| Maintain state and merge state updates | LangGraph engine |
| Construct ModelRequest and inject runtime | Framework |
| Filter tool definitions and choose model | Python middleware |
| Generate tool name and normal arguments | LLM, through provider integration |
| Execute tool and supply ToolRuntime | Framework tool execution machinery |
| Enforce resource permissions and perform operations | Python tool / backend |
| Convert ordinary tool result into ToolMessage | Framework |
| Generate final answer | LLM |
| Return resulting state | Agent |
| Display final answer | Application |

## 3. State and context

### 3.1 Define schemas, then supply values

```python
from dataclasses import dataclass
from langchain.agents import AgentState
from langchain.messages import HumanMessage

@dataclass(frozen=True)
class AnalysisContext:
    user_id: str
    analysis_mode: str

class TestingState(AgentState):
    project_id: str
    analysis_count: int

context = AnalysisContext(user_id="U104", analysis_mode="advanced")
state = TestingState(
    messages=[HumanMessage(content="Show my progress")],
    project_id="P101",
    analysis_count=3,
)
# agent.invoke(state, context=context)
```

`context_schema=AnalysisContext` and `state_schema=TestingState` register structures, not actual values. The invocation supplies values. A TypedDict constructor produces an ordinary dictionary; it does not validate types at runtime. A dataclass produces an object with attributes; annotations alone do not validate types. `frozen=True` prevents ordinary attribute reassignment, not malicious access.

| State | Context |
|---|---|
| Dictionary-like working data | Application-provided object in this example |
| Messages, project_id, analysis_count | user_id, analysis_mode |
| Can evolve during execution | Intended to stay stable for this invocation |
| Passed as first argument to invoke | Passed as context= keyword |
| Tool: runtime.state["project_id"] | Tool: runtime.context.user_id |
| Middleware: request.state | Middleware: request.runtime.context |

Context is not nested inside state. The choice of where a field belongs depends on its purpose; project_id could instead be fixed context in another design.

```mermaid
flowchart LR
    A[Application] --> S[State input]
    A --> C[Context input]
    S --> G[Graph-managed state]
    C --> R[Runtime context]
    G --> T[ToolRuntime]
    R --> T
    T --> P[Python tool]
    G --> M[ModelRequest.state]
    R --> N[ModelRequest.runtime.context]
```

### 3.2 Normal tool arguments vs injected runtime

```python
@tool
def get_test_details(test_id: str, runtime: ToolRuntime) -> dict:
    """Retrieve a test record."""
    user_id = runtime.context.user_id
    # Check permissions and retrieve the record.
```

For a request about T102, the normalized model tool call might be:

```python
{"name": "get_test_details", "args": {"test_id": "T102"}, "id": "call_001"}
```

The model generates the requested operation and normal arguments. The provider/framework normalizes the call and its identifier. LangChain injects ToolRuntime; the application originally supplies the user ID and initial state. Runtime is hidden from the model-facing tool argument schema.

The model receives messages, system instructions and offered tool definitions by default, not every custom state field or context value. A tool can expose selected information through its result. Do not return sensitive context unnecessarily.

### 3.3 State evolution

```mermaid
sequenceDiagram
    participant A as Application
    participant G as Agent engine
    participant L as LLM
    participant T as Tool
    A->>G: Initial state + context
    G->>L: Messages + tool schemas
    L-->>G: AIMessage with tool call
    Note over G: Record AIMessage in state
    G->>T: Normal args + injected ToolRuntime
    T-->>G: Python result
    Note over G: Record ToolMessage in state
    G->>L: Updated messages + tool schemas
    L-->>G: Final AIMessage
    Note over G: Record final AIMessage
    G-->>A: Final state dictionary
```

Returning an ordinary dictionary from a tool produces a tool result, not an automatic update to custom state fields. In this lesson analysis_count stays 3. Explicit state updates using `Command` remain a pending lesson; do not directly mutate runtime.state as a substitute. Independent invocations do not automatically preserve state without persistence or explicitly carrying it forward.

## 4. Middleware and dynamic selection

Static selection uses the same configured model/tools on each call. Dynamic selection changes the model request according to application rules.

```python
@wrap_model_call
def filter_tools(request: ModelRequest, handler) -> ModelResponse:
    allowed_tools = [...]  # Python policy decision
    return handler(request.override(tools=allowed_tools))

@wrap_model_call
def select_model(request: ModelRequest, handler) -> ModelResponse:
    selected_model = advanced_model  # Example decision
    return handler(request.override(model=selected_model))
```

| API | Input | Output / responsibility |
|---|---|---|
| @wrap_model_call | Python middleware function | Registers a model-call wrapper |
| request.tools | ModelRequest | Currently offered tool objects |
| request.model | ModelRequest | Current model object |
| request.state | ModelRequest | Current graph state |
| request.runtime.context | ModelRequest | Invocation context |
| request.override(tools=...) | Replacement tool list | Modified ModelRequest |
| request.override(model=...) | Replacement model | Modified ModelRequest |
| handler(modified_request) | ModelRequest | Continues middleware/model call and returns ModelResponse |

The framework supplies request and handler, not the LLM. The handler may call the next middleware before the model. Overrides apply to the current call, not permanently to the agent configuration.

```mermaid
flowchart TD
    A[Default request: standard model + 4 tools] --> B[filter_tools]
    B --> C[Viewer: standard model + 3 read tools]
    C --> D[select_model]
    D --> E[Advanced mode: advanced model + 3 read tools]
    E --> F[Actual model call]
    F --> G[ModelResponse]
    G --> H[Return through middleware wrappers]
```

Both wrappers run for each model call. Role-based filtering uses context; progress-based filtering can use state. Model routing can use context, state, budget or task requirements. For example, a policy could offer a report tool after five analyses, or select an advanced model after repeated failures. Such policies require evaluation; a threshold is not proof of task complexity.

Tool filtering is not a security boundary. The backend must still enforce authorization on every operation. Model routing can reduce cost and latency but may reduce quality; measure rather than assume savings. Models must support compatible tool calls and message histories.

## 5. Integrated implementation

### Project structure

```text
langChain/
  .env
  .venv/
  day10/
    database.py
    permissions.py
    testing_tools.py
  day11/
    custom_state.py
    dynamic_tools.py
    dynamic_models.py
    integrated_agent.py
```

The following single-file integration reuses the Day 10 database and tools. It corrects an earlier example's dataclass inheritance issue: Day 10 UserContext was frozen, so a non-frozen dataclass cannot inherit from it. Here we use a standalone frozen AnalysisContext with the same user_id attribute expected by existing tools. Model IDs are configurable because availability changes. The example uses explicit model labels for logging rather than depending on provider-specific attributes.

### `day11/integrated_agent.py`

```python
import os
from dataclasses import dataclass
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent, AgentState
from langchain.tools import tool, ToolRuntime
from langchain.messages import HumanMessage
from langchain.agents.middleware import (
    wrap_model_call, ModelRequest, ModelResponse
)
from day10.database import USERS, TESTS
from day10.permissions import has_permission
from day10.testing_tools import (
    get_failed_tests, get_test_details, resolve_test
)

load_dotenv()

@dataclass(frozen=True)
class AnalysisContext:
    user_id: str
    analysis_mode: str

class TestingState(AgentState):
    project_id: str
    analysis_count: int

@tool
def get_investigation_progress(runtime: ToolRuntime[AnalysisContext]) -> dict:
    """Retrieve the current project's investigation progress."""
    user_id = runtime.context.user_id
    project_id = runtime.state["project_id"]
    count = runtime.state["analysis_count"]
    if not has_permission(user_id, project_id, "read"):
        return {"success": False, "error": "ACCESS_DENIED"}
    return {"success": True, "project_id": project_id,
            "analyzed_tests": count}

standard_id = os.getenv("STANDARD_MODEL", "gemini-3.5-flash-lite")
advanced_id = os.getenv("ADVANCED_MODEL", "gemini-2.5-pro")
standard_model = init_chat_model(standard_id, model_provider="google_genai", temperature=0.2)
advanced_model = init_chat_model(advanced_id, model_provider="google_genai", temperature=0.2)

READ_TOOLS = {"get_failed_tests", "get_test_details", "get_investigation_progress"}
WRITE_TOOLS = {"resolve_test"}

@wrap_model_call
def filter_tools(request: ModelRequest, handler) -> ModelResponse:
    user = USERS.get(request.runtime.context.user_id)
    role = user["role"] if user else None
    if role in {"admin", "developer"}:
        names = READ_TOOLS | WRITE_TOOLS
    elif role == "viewer":
        names = READ_TOOLS
    else:
        names = set()
    allowed_tools = [t for t in request.tools if t.name in names]
    print("Available tools:", [t.name for t in allowed_tools])
    return handler(request.override(tools=allowed_tools))

@wrap_model_call
def select_model(request: ModelRequest, handler) -> ModelResponse:
    mode = request.runtime.context.analysis_mode
    if mode == "advanced":
        selected, label = advanced_model, advanced_id
    elif mode == "standard":
        selected, label = standard_model, standard_id
    else:
        raise ValueError("Invalid analysis mode")
    print("Selected model:", label)
    return handler(request.override(model=selected))

agent = create_agent(
    model=standard_model,
    tools=[get_failed_tests, get_test_details, resolve_test,
           get_investigation_progress],
    state_schema=TestingState,
    context_schema=AnalysisContext,
    middleware=[filter_tools, select_model],
    system_prompt=(
        "You are a software testing assistant. Use tools for actual test "
        "information and investigation progress. Only resolve tests when "
        "explicitly requested. Never invent results or claim success without "
        "tool confirmation. Respect access-denied responses."
    ),
)

def main():
    user_id = "U104"  # Simulated authenticated identity
    project_id = "P101"
    if user_id not in USERS or not has_permission(user_id, project_id, "read"):
        raise PermissionError("Project access denied")
    mode = input("Analysis mode (standard/advanced): ").strip().lower()
    if mode not in {"standard", "advanced"}:
        raise ValueError("Invalid analysis mode")
    question = input("Employee: ").strip()
    if not question:
        raise ValueError("Empty question")
    context = AnalysisContext(user_id=user_id, analysis_mode=mode)
    state = TestingState(messages=[HumanMessage(content=question)],
                         project_id=project_id, analysis_count=3)
    before = {k: v["status"] for k, v in TESTS.items()}
    result = agent.invoke(state, context=context, config={"recursion_limit": 15})
    print("\nAgent:", result["messages"][-1].text)
    print("Project:", result["project_id"])
    print("Analysis count:", result["analysis_count"])
    print("Message types:", [type(m).__name__ for m in result["messages"]])
    after = {k: v["status"] for k, v in TESTS.items()}
    print("Changed tests:", {k: v for k, v in after.items() if before[k] != v})

if __name__ == "__main__":
    main()
```

### Run in PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
python -m day11.integrated_agent
```

Set `GOOGLE_API_KEY` in `.env`. Optionally set `STANDARD_MODEL` and `ADVANCED_MODEL` to accessible tool-calling Gemini model IDs. Never commit `.env`. Dependencies include langchain, langchain-google-genai and python-dotenv. This code assumes the existing Day 10 modules and compatible installed LangChain APIs.

## 6. Execution trace and component outputs

Scenario: Divya (U104, viewer), project P101, advanced mode, initial analysis_count=3, asks “Show my investigation progress.”

| Step | Component | Input | Output |
|---|---|---|---|
| 1 | Application | User question and configuration | AnalysisContext object + TestingState dictionary |
| 2 | Agent engine | invoke(state, context=...) | Initialized execution and ModelRequest |
| 3 | filter_tools | Request with four tools, U104 | Modified request with three read tools |
| 4 | select_model | Filtered request, advanced mode | Modified request using advanced_model |
| 5 | Model/provider | Messages, system prompt, three tool definitions | AIMessage containing get_investigation_progress call |
| 6 | Graph engine | AIMessage | State with recorded tool request |
| 7 | Tool execution machinery | Tool call, state, context | Injected ToolRuntime and executed Python function |
| 8 | Python tool | runtime.context and runtime.state | Dictionary: success, project_id, analyzed_tests |
| 9 | Framework | Tool result and call ID | ToolMessage recorded in state |
| 10 | Middleware chain | Updated request | Filtered tools and advanced model again |
| 11 | Model/provider | Updated messages including ToolMessage | Final AIMessage without tool requests (illustrative) |
| 12 | Agent engine | Final AIMessage | Final state dictionary |
| 13 | Application | Final state | Printed answer, project, count, message types and changed tests |

### Concrete intermediate outputs

```python
# Application context
AnalysisContext(user_id="U104", analysis_mode="advanced")

# Initial state (simplified)
{"messages": [HumanMessage(content="Show my investigation progress")],
 "project_id": "P101", "analysis_count": 3}

# Normalized model tool request (illustrative)
{"name": "get_investigation_progress", "args": {}, "id": "call_001"}

# Python tool result
{"success": True, "project_id": "P101", "analyzed_tests": 3}

# Conceptual ToolMessage (serialization can vary)
ToolMessage(content='{"success":true,"project_id":"P101","analyzed_tests":3}',
            tool_call_id="call_001")

# Final state (simplified)
{"messages": [human_message, ai_tool_request, tool_message, final_ai_message],
 "project_id": "P101", "analysis_count": 3}
```

These are illustrative snippets, not a standalone script. The model does not return the whole state; the agent does. A normal tool result is not a ModelResponse. The middleware handler returns ModelResponse; the model integration supplies AIMessage content within the model-call machinery.

### Expected terminal output (one possible run)

```text
Analysis mode (standard/advanced): advanced
Employee: Show my investigation progress.
Available tools: ['get_failed_tests', 'get_test_details', 'get_investigation_progress']
Selected model: gemini-2.5-pro
Available tools: ['get_failed_tests', 'get_test_details', 'get_investigation_progress']
Selected model: gemini-2.5-pro
Agent: Project P101 has analyzed 3 tests so far.
Project: P101
Analysis count: 3
Message types: ['HumanMessage', 'AIMessage', 'ToolMessage', 'AIMessage']
Changed tests: {}
```

The number of calls, generated wording and exact model identifiers may differ.

## 7. Testing and limitations

| User | Mode | Request | Expected check |
|---|---|---|---|
| U104 viewer | standard | Show progress | Standard model; three read tools; count 3 |
| U104 viewer | advanced | Show progress | Advanced model; same state |
| U104 viewer | standard | Resolve T102 | No write tool offered; changed tests empty |
| U101 developer | standard | Resolve T102 | Authorized; T102 becomes Resolved if tool called |
| U101 developer | advanced | Resolve T104 | Backend denies cross-project write; no change |
| U103 admin | advanced | Resolve T104 | Authorized if tool called |
| Unknown user | either | Any request | Application rejects identity |

Change the simulated user_id in main to test roles. The Day 10 database resets on process restart. Verify actual state changes, not only the LLM's claims. The Day 10 read tools use the user's assigned projects; the custom progress tool uses the selected project_id. A project in state does not automatically restrict all tools.

Limitations: simulated authentication, in-memory database, no persistent conversation history, fixed initial analysis count, no real cost measurement, no live API execution verified. Model IDs and installed API compatibility have not been verified in this environment. The integrated code is a learning reference, not production-ready. Tool authorization must remain enforced even if a model requests an unoffered tool. Explicit state updates, concurrency-safe reducers and durable execution are future topics.

## 8. Revision checklist

- [ ] Explain agent vs model vs tool vs execution engine.
- [ ] Explain which information is generated by the model and which is injected by the framework.
- [ ] Define state_schema and context_schema; supply values correctly to invoke.
- [ ] Explain TypedDict vs dataclass and their access syntax.
- [ ] Trace HumanMessage → AIMessage → ToolMessage → AIMessage.
- [ ] Explain ModelRequest, handler, ModelResponse and override.
- [ ] Implement role-based tool filtering and model routing.
- [ ] Explain why filtering is not authorization.
- [ ] Verify actual tool effects and final state.
- [ ] Explain why ordinary tool results do not update analysis_count.

### Practice

Add fast, standard and advanced modes with different model configurations. Then test viewer, developer and admin tool availability. Predict the middleware logs before running each case. Compare model calls, quality and actual tool effects.

### Checkpoint questions

1. Who creates ModelRequest, and who generates tool arguments?
2. Why does ToolRuntime expose both state and context?
3. Does request.override permanently change the agent configuration?
4. Can switching models erase graph-managed state? What compatibility issues remain?
5. Why does analysis_count remain unchanged after the progress tool returns?

### Official documentation for further reference

- [LangChain agents](https://docs.langchain.com/oss/python/langchain/agents)
- [LangChain tools](https://docs.langchain.com/oss/python/langchain/tools)
- [LangChain middleware](https://docs.langchain.com/oss/python/langchain/middleware/overview)
- [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview)

These links are reference destinations; their current contents were not independently checked while preparing this README.

**Day 11 status:** Parts 1–3 taught; integrated reference prepared. Live implementation and assessment remain pending. Explicit state updates with Command are still to be covered before advancing to Day 12.
