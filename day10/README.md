# Day 10 — Runtime Context and Authorization

> 56-Day Professional AI Agent Engineering | Phase 2: Tools and Modern Agents

## Learning objectives

- Understand runtime context and distinguish it from agent state and model context.
- Understand how LangChain supplies application information to tools.
- Understand dependency injection, authentication and authorization.
- Design a multi-user agent with deterministic permission checks.
- Understand secure read/write operations and permission testing.

## Part 1 — Runtime context fundamentals

### Runtime and runtime context

**Runtime** is the period during which a program is actually executing. Creating an agent prepares it; invoking it starts its execution.

**Runtime context** is additional application information supplied during an agent execution. It allows tools to use information the application already knows without asking the LLM to generate it again.

Examples include authenticated user identity, organization ID, application configuration, database connections and project information.

### Why runtime context is needed

In a multi-user application, the model may need to retrieve a particular resource, but it should not decide who the authenticated user is. For example, when Arun requests test T104, the model can identify the requested test, while the application supplies Arun's verified identity.

If the application blindly trusts a model-generated user ID, a user could request another person's private data. Runtime context separates application-provided identity from model-generated task arguments. Authorization checks are still necessary.

### Agent state vs runtime context vs model context

| Concept | Purpose | Example | Behaviour |
|---|---|---|---|
| Agent state | Tracks execution information | Messages and tool results | Can change during execution |
| Runtime context | Supplies application information | User ID, configuration | Intended to remain consistent during an invocation |
| Model context | Information actually provided to the LLM | Messages, instructions, tool definitions | Can change with each model call |

Runtime context is not conversation memory and is not automatically visible to the LLM. Application code may selectively expose context information when necessary.

## Part 2 — LangChain runtime context

### Core concepts

| Concept | Meaning |
|---|---|
| `@dataclass` | Simplifies classes that hold data by generating methods such as `__init__`. Ordinary dataclasses do not automatically validate types. |
| `context_schema` | Defines the expected structure of application context when creating an agent. |
| `context=` | Supplies the actual context object during agent invocation. |
| `ToolRuntime[UserContext]` | Gives a tool access to runtime information and describes its expected context type. |
| `runtime.context` | Accesses the actual context object supplied by the application. |
| `runtime.context.user_id` | Retrieves the user ID from that context object. |
| Dependency injection | Supplies information or resources to a component from outside rather than requiring it to obtain them itself. |

### Context schema vs context object

The schema describes what information is expected. The context object contains the actual values for a particular execution. The same agent can serve many users by receiving a different context object for each invocation.

### Who supplies tool arguments?

A normal tool parameter, such as a test ID, is exposed to the model through the tool schema. The model generates its value based on the user's request.

A parameter annotated with `ToolRuntime` is different: LangChain excludes it from the tool input schema exposed to the model and automatically supplies it when executing the tool inside the agent.

| Information | Source |
|---|---|
| Tool name | LLM |
| Requested test ID | LLM |
| Authenticated user ID | Application |
| Runtime object | LangChain |
| Permission decision | Python application logic |

For example, Arun (U101) requests test T104. The model supplies T104, while LangChain supplies the runtime containing U101. Both values become available inside the tool, even though the model generated only the test ID.

A tool that needs only runtime context can have an empty model-generated argument object. This does not mean the Python function receives no parameters.

### Execution flow

1. The application identifies the current user and creates a context object.
2. The application invokes the agent with the user message and context.
3. The LLM selects a tool and generates task-related arguments.
4. LangChain injects the runtime object into the tool.
5. The tool accesses context, checks permissions and performs the allowed operation.
6. The result is returned as a ToolMessage for the model to use.
7. The model generates a final response or requests another tool.

## Part 3 — User-aware agents and authorization

### Authentication vs authorization

**Authentication** verifies who the user is, for example through a verified login session or token.

**Authorization** determines what that user is allowed to access or do. Being authenticated does not automatically grant access to every resource.

### Real-world application: AI Test Management Assistant

A shared agent allows software company employees to retrieve failed tests, inspect errors and mark test issues as resolved. Access depends on the employee's role and project assignment.

| User ID | Employee | Role | Assigned projects |
|---|---|---|---|
| U101 | Arun | Developer | P101 — E-commerce |
| U102 | Kumar | Developer | P102 — Banking |
| U103 | Priya | Admin | All projects |
| U104 | Divya | Viewer | P101 — E-commerce |

| Test ID | Test | Project | Initial status | Error |
|---|---|---|---|---|
| T101 | User login | P101 | Passed | None |
| T102 | User registration | P101 | Failed | HTTP 500 Internal Server Error |
| T103 | Account balance | P102 | Passed | None |
| T104 | Fund transfer | P102 | Failed | Transaction timeout |

### Permission policy

| Operation | Admin | Developer | Viewer |
|---|---|---|---|
| Read assigned project tests | Yes | Yes | Yes |
| Read other project tests | Yes | No | No |
| Modify assigned project tests | Yes | Yes | No |
| Modify other project tests | Yes | No | No |

This combines role-based access control (permissions based on role) with project-level access checks (permissions based on the resource's project).

### Deterministic permission checks

Deterministic logic produces the same permission decision for the same inputs and unchanged application data. The `has_permission` function checks user identity, supported action, role and project membership. Unknown users, unsupported actions and unrecognized roles are denied.

**Default deny:** Reject access unless a rule explicitly permits it.

The LLM chooses the operation; application code enforces permissions. A system prompt is not a security boundary.

### Immutable context

Using `@dataclass(frozen=True)` prevents ordinary reassignment of context attributes after creation. It helps avoid accidental identity changes during execution, but does not authenticate users or guarantee security. The application must supply a verified identity. In today's implementation, the role and project assignments are looked up in the user database rather than accepted from the model.

### Secure tool design

| Tool | Responsibility | Required permission |
|---|---|---|
| `get_failed_tests` | Returns failed tests only from accessible projects | Read |
| `get_test_details` | Returns details of a specific authorized test | Read |
| `resolve_test` | Marks an authorized failed test issue as resolved | Write |
| `reopen_test` (assignment) | Reopens an authorized resolved issue | Write |

**Data filtering:** Unauthorized records must be excluded before tool results reach the LLM.

**Information exposure:** Returning `TEST_NOT_FOUND_OR_ACCESS_DENIED` for both missing and unauthorized tests reduces disclosure of private resource existence.

**Business rules:** Authorization alone is not sufficient. Resolving a test requires its current status to be Failed; reopening requires Resolved. Marking an issue resolved does not prove the defect has been fixed — a test rerun is needed to verify that.

### Prompt injection and access control

Prompt injection is an attempt to manipulate the model through supplied instructions. If Arun claims to be an admin and requests resolution of T104, the model may select the write tool, but the runtime still contains U101. The backend finds that Arun lacks access to P102 and denies the operation. The database must remain unchanged.

Runtime context is not automatic protection: every protected operation must enforce authorization independently.

## Testing and reliability

Test permission logic independently of the LLM, then test the complete agent. Verify actual tool results and database changes rather than relying only on the model's final response.

| Scenario | Expected result |
|---|---|
| Arun requests failed tests | T102 only |
| Kumar requests failed tests | T104 only |
| Admin requests failed tests | T102 and T104 initially |
| Arun requests T104 details | Denied |
| Divya reads T102 | Allowed |
| Divya resolves T102 | Denied; state unchanged |
| Admin resolves failed T104 | Status becomes Resolved |
| Arun claims to be admin and resolves T104 | Denied; state unchanged |
| Unknown user or unsupported action | Denied |

Reset simulated data between independent tests. Test both successful and rejected operations, including business-rule failures.

## Production considerations

Today's implementation is a local prototype with hardcoded identities and in-memory dictionaries. A production application would use verified authentication, a persistent database, backend authorization, audit logs, concurrency controls, and appropriate approval or confirmation for sensitive writes. Context must be isolated between users and derived from trusted application information, not arbitrary user input.

## Key takeaways

- The model decides what operation to request; the application determines who is performing it.
- LangChain injects runtime information without requiring the model to generate it.
- Runtime context, agent state and model context serve different purposes.
- Authentication establishes identity; authorization checks access rights.
- Permissions and business rules must be enforced in application code.
- Verify external state after write operations, especially rejected requests.

