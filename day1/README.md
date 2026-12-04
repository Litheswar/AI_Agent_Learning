# Day 1 — Introduction to AI Agents and LangChain

## Learning Objectives

- Understand the fundamentals of AI agents.
- Differentiate between LLM applications, workflows and agents.
- Understand the LangChain ecosystem and its architecture.
- Understand virtual environments and dependency management.
- Understand API key management and environment variables.
- Understand how LangChain communicates with an LLM.

---

# Part 1 — Introduction to AI Agents

## 1. What is an AI Agent?

An AI agent is a software system that uses an AI model to make decisions, select actions and interact with its environment to achieve a specified goal.

Unlike traditional applications that follow predefined instructions, an AI agent can dynamically determine its next action based on the current context and previous observations.

## 2. Core Components of an AI Agent

| Component | Responsibility |
|---|---|
| LLM | Reasoning and decision-making |
| Tools | Interacting with external systems |
| State | Maintaining current execution information |
| Memory | Retaining relevant information across interactions |
| Orchestration | Managing execution and control flow |
| Environment | External systems with which the agent interacts |

Memory and tools depend on the requirements of the agent.

## 3. Agent Execution Flow

```mermaid
flowchart TD
    A[User Goal] --> B[LLM Reasoning and Decision]
    B --> C[Action Execution]
    C --> D[Observation]
    D --> E{Goal Achieved?}
    E -->|No| B
    E -->|Yes| F[Final Response]
```

An agent can repeatedly observe results and determine its next action until the goal is achieved or a termination condition is reached.

## 4. LLM Application vs Workflow vs AI Agent

| Feature | LLM Application | Workflow | AI Agent |
|---|---|---|---|
| Execution | Direct model invocation | Predefined steps | Dynamic decisions |
| Control flow | Application-controlled | Developer-defined | Partly model-driven |
| Tool selection | Optional | Predefined | Dynamic |
| Autonomy | Low | Limited | Higher |
| Adaptability | Limited | Limited | Context-dependent |
| Example | Text summarizer | Document processing pipeline | Research assistant |

### LLM Application

An application that uses an LLM to perform a specific task.

**Example:** A text summarization application.

### Workflow

A system in which the developer defines the execution sequence and decision rules in advance.

**Example:** Extracting text from a document, summarizing it and saving the result.

### AI Agent

A system in which the LLM participates in determining the execution path and selecting appropriate actions.

**Example:** A research assistant that decides what information to retrieve and whether additional research is necessary.

## 5. Fundamental Difference

The primary difference between a workflow and an agent is who controls the execution flow.

- Workflow: The developer determines the execution path.
- Agent: The model dynamically influences the execution path within developer-defined boundaries.

Not every application that uses an LLM is an AI agent.

---

# Part 2 — LangChain Ecosystem

## 1. What is LangChain?

LangChain is an open-source framework for developing applications and agents powered by large language models.

It provides standardized interfaces, abstractions and integrations for working with LLMs and external systems.

LangChain is not an LLM. It is a framework for building applications using LLMs.

## 2. Why Do We Need LangChain?

Different LLM providers have different APIs, request formats and response structures.

LangChain reduces the complexity of managing these differences by providing standardized interfaces.

### Advantages

- Standardized model interaction.
- Integration with multiple LLM providers.
- Reusable application components.
- Prompt and message management.
- Tool integration.
- Structured output support.
- Agent development capabilities.

LangChain simplifies development but does not eliminate all provider-specific differences.

## 3. LangChain Ecosystem

| Component | Primary Responsibility |
|---|---|
| LangChain | LLM application and agent development |
| LangGraph | Stateful agent and workflow orchestration |
| LangSmith | Observability, debugging and evaluation |

### LangChain

Provides high-level abstractions and integrations for developing LLM-powered applications and agents.

### LangGraph

Provides low-level orchestration capabilities for building stateful workflows and agents.

Its responsibilities include:

- State management.
- Execution control.
- Conditional branching.
- Cyclic execution.
- Persistence.

### LangSmith

Provides observability and evaluation capabilities for LLM applications.

Its responsibilities include:

- Execution tracing.
- Debugging.
- Performance monitoring.
- Application evaluation.

## 4. Ecosystem Architecture

```mermaid
flowchart TD
    A[AI Application] --> B[LangChain]
    A --> C[LangGraph - When Required]
    B --> D[LLMs and Tools]
    C --> D
    E[LangSmith] -. Observability .-> A
    E -. Tracing .-> B
    E -. Tracing .-> C
```

These components have complementary responsibilities. A simple LangChain application does not necessarily require LangGraph or LangSmith.

---

# Part 3 — Environment Setup and First LLM Application

## 1. Virtual Environment

A virtual environment is an isolated Python environment that allows a project to maintain its own dependencies independently of other projects.

### Why Use a Virtual Environment?

- Prevent dependency conflicts.
- Maintain project-specific package versions.
- Avoid unnecessary modifications to global Python packages.
- Improve project reproducibility.

For example, two different projects can use different versions of LangChain without interfering with each other.

### Internal Working

A virtual environment maintains its own Python interpreter entry point and package installation directory.

Third-party libraries are stored inside the environment's `Lib/site-packages` directory on Windows.

Activating a virtual environment modifies the terminal's environment so that Python and pip commands use the project-specific environment.

### Important Points

- A virtual environment is created once per project.
- Activation is generally required once per terminal session.
- Installed libraries remain available after deactivation.
- Multiple Python files can share the same virtual environment.
- Activation is not mandatory when directly using the virtual environment's Python interpreter.
- A virtual environment does not protect secret API keys.

## 2. Dependency Management

| Library | Responsibility |
|---|---|
| langchain | LLM application development |
| langchain-google-genai | Google Gemini model integration |
| python-dotenv | Loading environment variables |

Pip installs the requested packages along with their required dependencies.

A `requirements.txt` file records package dependencies and versions, allowing other developers to reproduce the project's environment.

## 3. Project Configuration Files

| File or Folder | Responsibility |
|---|---|
| .venv/ | Isolated Python environment |
| .env | Environment configuration and secret credentials |
| .gitignore | Defines untracked files Git should ignore |
| requirements.txt | Records project dependencies |
| README.md | Project documentation |

## 4. API Key Management

An API key is a credential used to authenticate requests to an external API.

API keys should not be hardcoded inside source code because they may accidentally become publicly accessible.

### Purpose of the .env File

The `.env` file stores configuration values and sensitive credentials separately from application logic.

### Purpose of the .gitignore File

The `.gitignore` file prevents specified untracked files and directories from being included in Git commits.

### Security Considerations

- Never hardcode API keys.
- Never commit the `.env` file.
- Never print or publicly share API keys.
- A `.env` file is not encrypted.
- Previously committed secrets are not protected by adding them to `.gitignore` afterward.
- Exposed API keys should be revoked and replaced.

## 5. Environment Variables and Automatic Credential Discovery

Environment variables are key-value pairs that provide configuration information to running processes.

The `load_dotenv()` function reads values from the `.env` file and loads them into the current Python process's environment.

The Google GenAI integration automatically searches for recognized environment variables, such as `GOOGLE_API_KEY`, to obtain authentication credentials.

Therefore, the application does not need to explicitly retrieve and pass the API key during model initialization.

### Internal Credential Flow

```mermaid
flowchart TD
    A[.env File] --> B[load_dotenv]
    B --> C[Process Environment Variables]
    C --> D[Google GenAI Integration]
    D --> E[Authenticated API Request]
```

### Automatic vs Explicit Credential Discovery

| Automatic | Explicit |
|---|---|
| Library retrieves the credential | Developer retrieves the credential |
| Uses recognized environment variable names | Supports custom variable names |
| Requires less application code | Provides more explicit control |

## 6. Understanding ChatGoogleGenerativeAI

`ChatGoogleGenerativeAI` is a LangChain chat model integration that provides a standardized interface for communicating with Google's Gemini models.

It is responsible for:

- Configuring model parameters.
- Retrieving authentication credentials.
- Converting inputs into provider-compatible formats.
- Communicating with the Google API.
- Converting provider responses into LangChain message objects.

Initializing the model creates a configured Python object. It does not download the LLM or generate a response.

## 7. Understanding invoke()

The `invoke()` method is a synchronous execution interface used to pass input to a LangChain component and receive its result.

When invoked on a chat model, it sends a model request and waits for the response before continuing execution.

The returned result is an `AIMessage` object rather than a simple string.

## 8. Understanding AIMessage

An `AIMessage` is a LangChain message object representing a response generated by an AI model.

It can contain:

- Generated content.
- Response metadata.
- Token usage information.
- Tool calls, when applicable.
- Message identifiers.

The `response.text` property extracts the textual content from the response.

## 9. Internal LLM Execution Architecture

```mermaid
flowchart TD
    A[User Input] --> B[Python Application]
    B --> C[LangChain Chat Model]
    C --> D[Input Conversion]
    D --> E[Google GenAI SDK]
    E --> F[Authenticated API Request]
    F --> G[Gemini Model]
    G --> H[API Response]
    H --> I[LangChain AIMessage]
    I --> J[Text Extraction]
    J --> K[Final Output]
```

The actual Gemini model runs on Google's servers. The local Python application communicates with the model through an API.

## 10. What Did We Build?

A basic LLM application that accepts an input, communicates with Gemini through LangChain and returns a generated response.

It is not an AI agent because it does not involve dynamic action selection, autonomous execution or an agent reasoning loop.

---

# Key Takeaways

- An AI agent dynamically participates in controlling its execution.
- Not every LLM-powered application is an agent.
- LangChain provides standardized abstractions for LLM application development.
- LangGraph manages stateful execution and orchestration.
- LangSmith provides observability and evaluation.
- Virtual environments isolate project dependencies.
- Environment variables separate configuration from application logic.
- LangChain integrations can automatically discover API credentials.
- The invoke() method executes a synchronous model request.
- Chat models return structured message objects.
- External LLM providers execute the actual model inference.

---

# Revision Questions

1. What is an AI agent?
2. What is the difference between an LLM application, a workflow and an agent?
3. Who controls the execution flow in an agent?
4. Why do we use LangChain instead of directly interacting with provider APIs?
5. What are the responsibilities of LangChain, LangGraph and LangSmith?
6. Why are virtual environments necessary?
7. What happens internally when a virtual environment is activated?
8. What is the difference between .env and .venv?
9. How does .gitignore help protect API keys?
10. What happens internally when load_dotenv() is executed?
11. How does ChatGoogleGenerativeAI access the API key without explicitly passing it?
12. What happens during chat model initialization?
13. What happens internally when invoke() is called?
14. Why does a chat model return an AIMessage instead of a string?
15. Why is our first LangChain application not considered an AI agent?

---

# Day 1 — Learning Outcome

Successfully understood AI agent fundamentals, the LangChain ecosystem, Python dependency isolation, API credential management and the internal execution flow of a basic LangChain LLM application.