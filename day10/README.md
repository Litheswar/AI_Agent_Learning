# Day 10 — Runtime Context and Authorization

> 56-Day Professional AI Agent Engineering | Phase 2: Tools and Modern Agents

## Learning objectives

- Understand runtime context and distinguish it from agent state and model context.
- Supply application information using `context_schema`, `ToolRuntime` and `runtime.context`.
- Understand dependency injection, authentication and authorization.
- Build a multi-user software testing assistant with deterministic permission checks.

## Part 1 — Runtime context fundamentals

Runtime is the period during which a program executes. Runtime context is additional application information supplied during an agent execution, such as authenticated user identity, role, organization ID or database connections.

| Concept | Purpose | Example |
|---|---|---|
| Agent state | Tracks information that can change during execution | Messages and tool results |
| Runtime context | Supplies application information intended to remain consistent during execution | User ID and role |
| Model context | Information actually provided to the LLM | Messages, instructions and tool definitions |

Runtime context is not automatically visible to the LLM and is not conversation memory.

## Part 2 — LangChain implementation

### Core concepts

| Concept | Meaning |
|---|---|
| `@dataclass` | Generates common methods such as `__init__` for a data-holding class |
| `context_schema` | Defines the expected context structure |
| `context=` | Supplies actual context during invocation |
| `ToolRuntime[UserContext]` | Gives a tool access to runtime information, with an expected context type |
| `runtime.context` | Accesses the supplied context object |
| Dependency injection | Supplies required information or resources from outside a component |

### Example

```python
from dataclasses import dataclass
from langchain.agents import create_agent
from langchain.tools import tool, ToolRuntime

@dataclass
class UserContext:
    user_id: str

@tool
def get_current_user(runtime: ToolRuntime[UserContext]) -> str:
    """Retrieve the current user's ID."""
    return runtime.context.user_id

# model is an initialized LangChain chat model.
agent = create_agent(
    model=model,
    tools=[get_current_user],
    context_schema=UserContext
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "What is my user ID?"}]},
    context=UserContext(user_id="U101")
)
```

### Who supplies tool arguments?

For a tool with this signature:

```python
@tool
def get_test_details(
    test_id: str,
    runtime: ToolRuntime[UserContext]
) -> dict:
    """Retrieve a specific test."""
    user_id = runtime.context.user_id
    # Retrieve authorized test data here.
```

The model generates the task-related argument:

```json
{"name": "get_test_details", "args": {"test_id": "T104"}}
```

LangChain automatically supplies the `runtime` parameter when executing the tool. It is excluded from the tool input schema exposed to the model. The application supplies the context containing `user_id`.

Execution flow:

```text
User request --> LLM --> Tool name and task arguments
                              |
Application context --> LangChain runtime
                              |
                         Python tool
                              |
                       ToolMessage --> LLM --> Final response
```

The same agent can serve multiple users by receiving different context objects on separate invocations.

## Part 3 — User-aware agent and permissions

Authentication verifies **who the user is**. Authorization checks **what the user is allowed to access or do**.

### Simulated users and tests

| User ID | Name | Role |
|---|---|---|
| U101 | Arun | developer |
| U102 | Kumar | developer |
| U103 | Priya | admin |

| Test ID | Name | Owner | Status | Error |
|---|---|---|---|---|
| T101 | User login | U101 | Passed | None |
| T102 | User registration | U101 | Failed | HTTP 500 |
| T103 | Account verification | U102 | Passed | None |
| T104 | Payment processing | U102 | Failed | Payment gateway timeout |

### Permission policy

- Developers can access only their own tests.
- Admins can access all tests.
- Unknown users, mismatched roles and unsupported roles are denied.

```python
from dataclasses import dataclass
from day10.test_database import USERS

@dataclass(frozen=True)
class UserContext:
    user_id: str
    role: str

def can_access_test(context: UserContext, owner_id: str) -> bool:
    user = USERS.get(context.user_id)
    if user is None:
        return False
    if user["role"] != context.role:
        return False
    if context.role == "admin":
        return True
    if context.role == "developer":
        return context.user_id == owner_id
    return False
```

`frozen=True` prevents ordinary attribute reassignment; it does not authenticate users or provide a security boundary. **Default deny** means rejecting access unless a rule explicitly permits it.

### Secure tools

- `get_test_details`: retrieves a test only after checking ownership and role. Returns `TEST_NOT_ACCESSIBLE` for both missing and unauthorized tests to avoid directly revealing whether private tests exist.
- `get_failed_tests`: filters out unauthorized tests before returning failed-test information to the model.

The LLM selects operations; Python enforces permissions. A user message claiming to be an admin must not change the authenticated identity or role.


## Revision questions

1. What is the difference between `context_schema` and `context=`?
2. Who supplies ordinary tool arguments and the `ToolRuntime` parameter?
3. How does runtime context differ from agent state and model context?
4. What is the difference between authentication and authorization?
5. Why does a developer claiming to be an admin in a prompt not gain permission?
6. Why should unauthorized information be filtered before it reaches the model?


