# Day 8 — Modern LangChain Agents

> Phase 2 · Professional AI Agent Engineering · Revision notes

**Goal:** Understand how `create_agent()` replaces the manual tool execution loop, how agent invocations work, and how to maintain conversation history.

## 1. Quick revision: What is an agent?

An AI agent combines a model, tools and a mechanism that manages their communication. The model decides which tool to request; the application executes the tool. The model does not directly execute Python functions.

On Day 7, we manually implemented tool binding, a tool registry, repeated model calls, tool execution, ToolMessages and stopping conditions. On Day 8, we used LangChain to manage this process automatically.

## 2. `create_agent()`

`create_agent()` is a factory function that creates an agent using a model, tools and instructions. Its underlying execution engine is LangGraph.

```python
from langchain.agents import create_agent

agent = create_agent(
    model=model,
    tools=[add, multiply],
    system_prompt="You are a mathematical assistant."
)
```

| Parameter | Meaning |
|---|---|
| `model` | The LLM that makes decisions and generates answers. |
| `tools` | The operations the agent can request. |
| `system_prompt` | Instructions describing how the agent should behave. |

Creating the agent does not immediately invoke the LLM. We do not need to manually call `bind_tools()` because the framework handles binding.

A model can be initialized separately with `init_chat_model()` or specified using a provider-prefixed model string, such as `google_genai:gemini-3.5-flash-lite`. The separate initialization approach makes model settings easier to configure. Use a model ID supported by your account.

## 3. Model invocation vs agent invocation

Invocation simply means calling a component to perform its operation.

### Model invocation

```python
model_with_tools = model.bind_tools([multiply])
response = model_with_tools.invoke("Multiply 5 and 10")
```

```mermaid
flowchart TD
    A[User question] --> B[LLM]
    B --> C[AIMessage requesting multiply]
    C --> D[Model invocation returns]
    D --> E[Developer must execute tool and send result back]
```

The returned object is an `AIMessage`. If the model requests a tool, `response.tool_calls` contains its name, arguments and ID. `response.text` may be empty because the model has requested an operation rather than generated a final answer.

### Agent invocation

```python
from langchain.messages import HumanMessage

result = agent.invoke({
    "messages": [HumanMessage(content="Multiply 5 and 10")]
})
print(result["messages"][-1].text)
```

```mermaid
flowchart TD
    A[User question] --> B[agent.invoke]
    B --> C[LLM: request multiply 5 and 10]
    C --> D[Runtime executes Python tool]
    D --> E[ToolMessage: 50]
    E --> F[LLM: observes result]
    F --> G[Final AIMessage: answer is 50]
    G --> H[Return state dictionary]
```

| Feature | `model_with_tools.invoke()` | `agent.invoke()` |
|---|---|---|
| Calls | One model operation | Entire agent task |
| Input | String or messages | Dictionary containing messages |
| Output | AIMessage | Resulting state dictionary |
| Tool execution | Developer handles it | Framework handles it |
| Repeated model calls | Developer handles them | Framework handles them |

**Remember:** One agent invocation can contain multiple model invocations and tool executions. The exact number depends on the model's decisions.

## 4. The internal agent loop

```mermaid
flowchart TD
    A[Start with messages] --> B[Invoke model]
    B --> C[Append AIMessage]
    C --> D{Tool calls present?}
    D -->|Yes| E[Execute requested tools]
    E --> F[Append ToolMessages]
    F --> B
    D -->|No| G[Return final state]
```

The cycle is **Decide → Act → Observe → Repeat**. Normal completion happens when the model stops requesting tools. Errors or execution limits can also stop the agent; no tool calls does not guarantee a correct answer.

Example: Add 5 and 10, then multiply the result by 3.

| Step | Operation | Result |
|---|---|---|
| 1 | Model invocation | Requests `add(5, 10)` |
| 2 | Tool execution | 15 |
| 3 | Model invocation | Requests `multiply(15, 3)` |
| 4 | Tool execution | 45 |
| 5 | Model invocation | Final answer: 45 |

Illustrative total: **1 agent invocation, 3 model invocations, 2 tool executions**.

## 5. Messages and agent state

Agent state means the information maintained while the agent performs its task. In our examples, the important field is `messages`.

| Message | Meaning |
|---|---|
| `SystemMessage` | Instructions for the model. |
| `HumanMessage` | User input. |
| `AIMessage` | Model answer or tool requests. |
| `ToolMessage` | Result of a tool execution, linked to the request by its call ID. |

Example returned state (simplified representation):

```python
result = {
    "messages": [
        HumanMessage(content="Multiply 5 and 10"),
        AIMessage(...),   # Tool request
        ToolMessage(...), # Result: 50
        AIMessage(...)    # Final answer
    ]
}
```

The ellipses above are illustrative placeholders, not executable message constructors.

To extract the final answer after normal completion:

```python
messages = result["messages"]
last_message = messages[-1]
answer = last_message.text
```

Equivalent: `result["messages"][-1].text`.

Inputs can also be provided as dictionaries:

```python
agent.invoke({
    "messages": [{"role": "user", "content": "Hello"}]
})
```

## 6. Conversation history across invocations

The agent automatically maintains messages **during one invocation**. With our current configuration, it does not automatically retain them **between separate invocations**.

```python
messages = []
while True:
    question = input("You: ").strip()
    if question.lower() == "exit":
        break
    if not question:
        continue
    messages.append(HumanMessage(content=question))
    result = agent.invoke({"messages": messages})
    messages = result["messages"]
    print("Agent:", messages[-1].text)
```

```mermaid
flowchart TD
    A[Create empty messages list once] --> B[Read user question]
    B --> C{Exit?}
    C -->|Yes| H[Stop]
    C -->|No| D[Append HumanMessage]
    D --> E[Invoke agent with entire history]
    E --> F[Replace list with returned messages]
    F --> G[Print final answer]
    G --> B
```

The most important line is `messages = result["messages"]`. It preserves old messages and newly generated AI and tool messages for the next question.

Example conversation:

```text
You: Add 10 and 20
Agent: 30
You: Multiply that result by 5
Agent: 150
You: Add 50 to that
Agent: 200
```

If `messages = []` is placed inside the loop, the history resets on each turn. If the program closes, the list in RAM is lost. Checkpointers are a framework feature for saving state; we will study them later. State is working information; memory is information retained for later use.

## 7. Practical project: AI Software Testing Assistant

The agent analyzes simulated test results, identifies failed tests and suggests possible investigations. It does not execute actual software tests or modify source code.

```text
langChain/
├── .env
└── day8/
    ├── basic_agent.py
    ├── conversation_agent.py
    ├── test_database.py
    ├── testing_tools.py
    ├── testing_agent.py
    └── check_tools.py
```

| File | Responsibility |
|---|---|
| `test_database.py` | Stores simulated test results in a dictionary. |
| `testing_tools.py` | Defines read-only tools and input validation. |
| `testing_agent.py` | Creates and runs the conversational agent. |
| `check_tools.py` | Tests the tools independently of the LLM. |

### Available tools

| Tool | Input | Output |
|---|---|---|
| `get_test_summary` | None (`{}` when invoked directly) | Total, passed, failed and pass percentage |
| `get_failed_tests` | None | Failed test IDs and names |
| `get_test_details` | Test ID | Status and error details |

### Sample database

| ID | Test | Status | Error |
|---|---|---|---|
| T101 | User login | Passed | None |
| T102 | User registration | Failed | Expected HTTP 201, received HTTP 500 |
| T103 | Fetch user profile | Passed | None |
| T104 | Payment processing | Failed | Payment gateway connection timed out |
| T105 | User logout | Passed | None |

Total: 5; passed: 3; failed: 2; pass rate: **60%**.

### Investigation workflow

```mermaid
flowchart TD
    A[Find failed tests and suggest fixes] --> B[Agent invokes model]
    B --> C[get_failed_tests]
    C --> D[T102 and T104]
    D --> E[Model requests details]
    E --> F[get_test_details T102]
    E --> G[get_test_details T104]
    F --> H[ToolMessages returned]
    G --> H
    H --> I[Model generates investigation suggestions]
    I --> J[Final answer]
```

The model chooses the tools; the developer does not hardcode this sequence. The actual sequence may differ. The confirmed errors are HTTP 500 and a timeout; suggested causes are hypotheses, not proven root causes.

### Validation and testing

`TestInput` uses Pydantic to require a test ID matching `^T[0-9]{3}$`. An invalid ID such as `123` fails input validation. A valid but nonexistent ID such as `T999` passes format validation but returns `TEST_NOT_FOUND` from the tool.

Run from the project root in PowerShell:

```powershell
python -m day8.check_tools
python -m day8.testing_agent
```

The tool checks do not require an LLM API call. Test summary counts, failed IDs, details, missing IDs and invalid input separately before testing the full agent.

## 8. Engineering lessons

- Use Python tools for exact calculations rather than relying on LLM arithmetic.
- Register only tools the agent actually needs. A defined but unregistered tool is not available through this agent's tool registry.
- A system prompt guides behavior but is not a security boundary.
- Distinguish incorrect tool implementation, incorrect tool selection and incorrect final model answers.
- Test individual tools before evaluating the complete agent.
- Framework-managed execution does not remove the need for permissions, error handling, budgets and testing.

## 9. Quick revision questions and answers

1. **Why use `create_agent()`?** It manages the model-tool loop, tool binding and messages automatically.
2. **What does `model.invoke()` return?** An AIMessage for the chat models studied here.
3. **What does `agent.invoke()` return?** The resulting state dictionary, including messages.
4. **Why can one agent invocation call the LLM multiple times?** The model may need to observe tool results before deciding what to do next.
5. **Why save `result["messages"]`?** To carry the complete updated conversation into the next invocation.
6. **Does the current agent remember after restarting?** No. The Python list is lost when the process ends.
7. **Why pass the entire ToolCall to a tool in the manual approach?** LangChain can execute it and construct a ToolMessage with the matching call ID automatically; passing only arguments returns the raw result for our simple tools.
8. **Can an unregistered tool be executed by this agent?** No, not through its registered tool interface.

## 10. Practice and progress

- [x] Part 1 — Agent abstraction and creation; checkpoint reviewed.
- [x] Part 2 — Configuration and message state; checkpoint reviewed.
- [x] Part 3 — Software testing assistant lesson covered.
- [ ] Run the example scripts and verify outputs.
- [ ] Add `get_passed_tests()` and register it; test for T101, T103 and T105.
- [ ] Complete Part 3 checkpoint assessment.

**Next:** Day 9 — Agent lifecycle, model decisions, observations and stopping conditions.

**Limitations:** These notes summarize today's lessons. Example invocation paths are illustrative, not live execution traces. The scripts and Gemini connection have not been verified here. The prototype uses simulated data, manual in-memory conversation history and no custom execution budget or comprehensive error handling.

Reference: [LangChain agents documentation](https://docs.langchain.com/oss/python/langchain/agents).
