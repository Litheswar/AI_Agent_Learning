# Day 3 — Messages and Prompt Engineering

## Part 1 — Messages and Message Roles

A **message** is a structured unit of communication containing a role (who is speaking or what the message does) and content (the actual information).

| Message type | Purpose |
|---|---|
| `SystemMessage` | Defines the model's behavior, role and instructions. |
| `HumanMessage` | Represents the user's question or input. |
| `AIMessage` | Represents the model's response or a previous assistant message. |
| `ToolMessage` | Represents the result of a tool execution. |

Separating messages helps the model distinguish instructions, user requests and previous responses. System instructions guide behavior but do not guarantee it.

### Conversation History

Independent `model.invoke()` calls do not automatically remember previous conversations. The application must provide relevant previous messages along with the latest question.

For example, if the user says "I am learning Python" and later asks "What am I learning?", the model needs the earlier message to answer based on that context.

### Internal Working

```text
Message objects → LangChain → Provider-specific format
→ Tokenization → LLM inference → AIMessage
```

The model processes tokens, not Python message objects. LangChain handles the conversion to the provider's expected format.

## Part 2 — Prompt Templates and Composition

A **prompt** is the input given to an LLM containing instructions, questions, context or examples.

A **prompt template** is a reusable prompt structure containing fixed instructions and dynamic placeholders.

Example: `Explain {topic} for a {level} learner.`

- **Static content:** Instructions that remain unchanged.
- **Dynamic content:** Values such as topic and level that change with each request.

### PromptTemplate vs ChatPromptTemplate

| Feature | `PromptTemplate` | `ChatPromptTemplate` |
|---|---|---|
| Structure | Text-based | Role-based messages |
| Creation method | `from_template()` | `from_messages()` |
| Formatting method | `format()` | `format_messages()` |
| Formatted output | String | List of message objects |
| Use case | Simple text prompts | Chat applications and agents |

Both can be used with chat models. `ChatPromptTemplate` is useful when system and human roles need to remain separate.

Formatting a template is a local Python operation. It does not call the LLM or consume API tokens. Missing required variables cause a formatting error.

### Prompt Composition

Prompt composition means combining smaller prompt components into one complete prompt. For example, combine a mentor role, teaching instructions and a dynamic user request.

This improves reusability and makes instructions easier to maintain.

## Part 3 — Practical Implementation

All three programs use Gemini through LangChain's `init_chat_model()` and send messages using `model.invoke()`.

| File | Purpose | Main concept |
|---|---|---|
| `programming_mentor.py` | Explains a topic based on the learner's level. | Dynamic prompt templates |
| `conversation.py` | Answers follow-up questions using previous messages. | Conversation history |
| `interview_mentor.py` | Generates three interview questions based on domain and candidate level. | Dynamic prompts and composition |

### Programming Mentor

Accepts a topic and knowledge level, combines the mentor role with teaching instructions, and formats them into a `SystemMessage` and `HumanMessage`.

```text
Topic + Level → ChatPromptTemplate → Formatted messages
→ Model invocation → Personalized explanation
```

### Conversation

Maintains a Python list of messages and uses a loop to accept multiple questions. Each user question is appended as a `HumanMessage`, and the returned `AIMessage` is appended directly to the list.

```text
User question → Append to history → Send complete history
→ Receive AIMessage → Append response → Repeat
```

- `messages.append(response)` preserves the message role and metadata; `response.text` only contains text.
- History is stored in RAM and is lost when the program closes.
- Sending growing conversation history increases input token usage.

### Interview Mentor

Accepts a technical domain and candidate level. The system message defines the interviewer role and asks for three suitable questions; the human message supplies the domain.

```text
Domain + Level → Format messages → Gemini → Three interview questions
```

This uses the same template-based approach as the programming mentor, but for a different task.

### Key Architectural Difference

Prompt templates control **how messages are constructed**. Conversation history controls **which previous messages are retained and sent to the model**.

They are complementary concepts and can be combined in one application. The two mentor programs generate one response per execution, while the conversation program supports multiple turns.

## Key Takeaway

Day 3 focused on constructing structured, reusable inputs for LLMs and managing conversational context manually. These programs are LLM applications, not autonomous agents.
