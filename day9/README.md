# Day 9 — Agent Lifecycle, Decision-Making and Debugging

**Phase 2:** Tools and Modern Agents | **Course:** 56-Day AI Agent Engineering

## Learning objectives

- Understand the complete lifecycle of an AI agent.
- Understand how models select tools and use their results.
- Distinguish business failures from execution failures.
- Control repeated execution using stopping conditions.
- Inspect messages, tool requests, token usage and execution time.
- Identify which component caused an incorrect response.

## Part 1 — Agent Lifecycle

### What is an agent lifecycle?

The agent lifecycle is the sequence of stages an agent goes through from receiving a request to returning its result.

```mermaid
flowchart TD
    A[Receive input] --> B[Prepare context]
    B --> C[Model decision]
    C --> D{Tool calls present?}
    D -->|Yes| E[Execute tools]
    E --> F[Observe tool results]
    F --> C
    D -->|No| G[Return final state]
```

### Execution stages

| Stage | Responsibility |
| --- | --- |
| Receive input | Accept the user's request as a message. |
| Prepare context | Provide instructions, messages and tool definitions to the model. |
| Model decision | Generate an answer or request tools. |
| Tool execution | The agent runtime executes the requested Python tools. |
| Observation | Add tool results to the message history and call the model again. |
| Completion | Return the resulting agent state when no further tool calls are requested. |

### Important terms

- **Initial state:** Information available when the agent starts executing.
- **Context:** Information provided to the model to help it understand the task and decide what to do.
- **Observation:** Information received after performing an action, such as a tool result.
- **Agent loop:** The repeated process of deciding, acting and observing.

The agent loop is part of the lifecycle. The lifecycle includes the entire process, including input preparation and returning the result.

### Message types

| Message | Purpose |
| --- | --- |
| `HumanMessage` | User request. |
| `AIMessage` | Model response, potentially containing tool requests. |
| `ToolMessage` | Result of a tool request. |

## Part 2 — Agent Decisions and Stopping Conditions

### How does the model decide?

The model selects its next action using the user request, system instructions, available tool definitions, previous messages and tool results. Tool selection is not guaranteed to be correct.

For our software testing agent, a possible execution is:

```text
User: Investigate all failed tests.
    -> Model requests get_failed_tests()
    -> Tool returns T102 and T104
    -> Model requests get_test_details() for both IDs
    -> Tools return HTTP 500 and gateway timeout details
    -> Model generates the final answer
```

This is observation-based decision-making: using the result of an earlier action to decide what to do next. The developer does not need to hardcode the tool sequence.

### Business failure vs execution failure

| Business failure | Execution failure |
| --- | --- |
| An application requirement cannot be satisfied. | An operation cannot execute normally. |
| Example: `TEST_NOT_FOUND`. | Example: database connection exception. |
| May return a structured error result. | May raise a Python exception. |

Both kinds of failure can be anticipated and handled. A business failure does not necessarily mean the Python function crashed.

### Error recovery

Error recovery means handling a failed operation and attempting an appropriate next action. For example, after receiving `TEST_NOT_FOUND`, the model may retrieve the list of failed tests to identify a valid ID. Recovery is not guaranteed.

### Agent loop problems

An agent may repeatedly request the same tool without making progress. This increases token consumption, cost and latency.

### Stopping conditions

A stopping condition is a rule that determines when an agent should stop executing.

- **Normal stopping:** The model returns a response without further tool calls.
- **Forced stopping:** The application enforces an execution limit.

Normal completion does not guarantee that the answer is correct.

### Execution limit

```python
from langgraph.errors import GraphRecursionError

try:
    result = agent.invoke(
        {"messages": messages},
        config={"recursion_limit": 15}
    )
except GraphRecursionError:
    print("Agent stopped: Execution limit reached.")
```

`recursion_limit` limits graph execution steps, not the exact number of model calls or tool calls. The agent may finish earlier. This is not a complete token, cost or time budget.

## Part 3 — Observing and Debugging Agents

### Execution trace

An execution trace is a record of operations performed while completing a request. It helps us inspect selected tools, arguments, results and final responses.

### Debugging

Debugging means identifying the cause of a problem and correcting it.

| Observed problem | Component to investigate first |
| --- | --- |
| Wrong tool selected | Model decision and tool descriptions |
| Wrong test ID supplied | Model-generated tool arguments |
| Correct arguments but incorrect tool result | Tool implementation or data source |
| Correct tool result but incorrect final answer | Model response generation |

### Important Python and LangChain syntax

#### Identify message types

```python
isinstance(message, AIMessage)
```

`isinstance()` checks whether an object belongs to a class or its subclasses. We use it to distinguish human, AI and tool messages.

#### Inspect tool requests

```python
for call in message.tool_calls:
    print(call["name"])
    print(call["args"])
    print(call["id"])
```

One AIMessage may contain multiple tool requests. A tool call ID connects a request with its corresponding ToolMessage through `message.tool_call_id`.

#### Inspect reported token usage

```python
if message.usage_metadata:
    total_tokens += message.usage_metadata.get("total_tokens", 0)
```

Usage metadata may contain input, output and total token counts. Missing metadata means the reported total may be incomplete.

#### Measure execution time

```python
from time import perf_counter

start_time = perf_counter()
result = agent.invoke({"messages": messages})
end_time = perf_counter()

print(round(end_time - start_time, 2))
```

`perf_counter()` measures elapsed time. **Latency** is the time taken to complete a request.

### Execution inspector metrics

| Metric | Meaning |
| --- | --- |
| Model calls | Number of generated AIMessages in this single-request example. |
| Tool requests | Number of tool calls requested by the model. |
| Tool results | Number of returned ToolMessages, including error results. |
| Reported tokens | Sum of available token usage metadata. |
| Execution time | Elapsed time of the agent invocation. |

These counts are not a complete record of API retries or failed model attempts. A ToolMessage does not necessarily mean a successful operation.

### `invoke()` vs `stream()`

| `agent.invoke()` | `agent.stream()` |
| --- | --- |
| Waits for execution to finish. | Provides incremental updates during execution. |
| Returns the final state. | Can report model and tool updates as they occur. |
| Useful for inspecting completed requests. | Useful for observing ongoing execution. |

## Project structure

```text
langChain/
├── day8/
│   ├── test_database.py
│   └── testing_tools.py
├── day9/
│   ├── agent_inspector.py
│   └── README.md
├── .env
└── .venv/
```

The inspector reuses the Day 8 software testing tools. No additional packages are required if the previous lessons' environment is configured.

Run from the project root:

```powershell
python -m day9.agent_inspector
```

### Example requests

| Request | Expected observation |
| --- | --- |
| Hello | Normally no tool requests. |
| What is the pass percentage? | Test summary; 60% with the sample database. |
| Which tests failed? | T102 and T104. |
| Investigate all failed tests | Failed-test retrieval followed by detail requests. |
| Retrieve test T999 | `TEST_NOT_FOUND` result. |

Actual model decisions, call counts, token usage and execution time may vary.

## Practical assignment

Extend the inspector to count requests for each individual tool using a dictionary.

Example expected output for one possible failed-test investigation:

```text
--- TOOL USAGE ---
get_failed_tests: 1
get_test_details: 2
```

Test with a greeting, a summary request and a failed-test investigation. Experiment with different recursion limits and observe whether execution completes or stops early.

## Revision questions

1. What is the difference between the agent lifecycle and the agent loop?
2. What is an observation, and which message type communicates a tool result?
3. How do tool results influence the next model decision?
4. What is the difference between business and execution failures?
5. Why do we need a recursion limit?
6. If one AIMessage contains three tool requests and a final AIMessage follows, how many model responses and tool requests are counted? (Two responses, three requests.)
7. How do we identify whether a failure occurred in tool selection, tool execution or final response generation?
8. What is the difference between `invoke()` and `stream()`?

## Limitations and progress

- The inspector uses returned messages, not a full tracing framework.
- Intermediate messages may be unavailable if invocation raises an exception before returning state.
- Individual tool durations and API retries are not measured.
- Sensitive production data should be filtered before logging messages.
- Lesson coverage is complete; practical execution and final assessment remain to be verified.

## References

- [LangChain agents](https://docs.langchain.com/oss/python/langchain/agents)
- [LangChain streaming](https://docs.langchain.com/oss/python/langchain/streaming)
- [LangGraph recursion limit](https://docs.langchain.com/oss/python/langgraph/GRAPH_RECURSION_LIMIT)

## Next — Day 10

Runtime context: providing application information such as user IDs, permissions, dependencies and configuration to agents and tools.
