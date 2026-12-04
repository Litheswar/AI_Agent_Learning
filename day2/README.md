# Day 2 — Chat Models and Model Providers

## Part 1 — Chat Models and Providers

### Chat model
A chat model accepts structured conversational messages and generates a context-aware assistant response. It can use previous messages when they are supplied as input; it does not automatically remember earlier API requests.

| Text completion model | Chat model |
|---|---|
| Accepts a text prompt | Accepts structured messages |
| Generates a text continuation | Generates an assistant response |
| Conversation is manually formatted | Conversation is message-based |

Both can use next-token prediction internally. The main difference is the interaction interface, not necessarily the neural network architecture.

### Model provider
A model provider is a company or service that makes AI models available through APIs, SDKs or hosted infrastructure. For example, Google is the provider and Gemini is the model family.

| Provider | Model family | LangChain integration |
|---|---|---|
| Google | Gemini | `langchain-google-genai` |
| OpenAI | GPT | `langchain-openai` |
| Anthropic | Claude | `langchain-anthropic` |
| Mistral AI | Mistral | `langchain-mistralai` |

### Model abstraction
LangChain provides a common interface for different models, hiding many provider-specific details. The model initialization may change when switching providers, but basic invocation through `model.invoke()` remains the same. This reduces code changes and improves maintainability. Model capabilities and behavior can still differ.

**Internal flow:** Python application → LangChain integration → Provider API → LLM inference (tokenization, Transformer, token generation) → LangChain `AIMessage` → Application.

LangChain manages the interaction; the provider performs the actual inference.

## Part 2 — Model Configuration and Selection

Model configuration means setting parameters that control an already-trained model during inference, not training or changing its weights.

| Parameter | Purpose |
|---|---|
| `model` | Selects the model identifier. |
| `temperature` | Adjusts token probabilities and randomness. |
| `max_tokens` | Limits generated tokens. |
| `top_p` | Restricts the candidate token pool. |
| `timeout` | Limits how long an operation waits. |
| `max_retries` | Limits additional attempts after retryable failures. |

Supported parameters and values vary by provider and model.

### Temperature
Temperature scales the model's logits before softmax: `softmax(logits / T)` for T > 0.

- Low temperature: favors more probable tokens; useful for extraction and classification.
- High temperature: makes less probable tokens more likely; useful for brainstorming and creative tasks.
- Zero temperature usually requests greedy or near-deterministic generation, but does not guarantee identical or factually correct answers.

Higher temperature increases diversity, not factual accuracy.

### Top-p (nucleus sampling)
Top-p selects the smallest group of highest-probability tokens whose cumulative probability reaches the threshold. Sampling occurs within that group after renormalizing probabilities.

Example: token probabilities are 50%, 25%, 15%, 7% and 3%. With `top_p=0.8`, the first three tokens are included because their cumulative probability reaches 90%, crossing 80%.

**Temperature vs top-p:** Temperature changes the probability distribution; top-p restricts the eligible tokens. Start by adjusting one rather than both together.

### Max tokens and context window
`max_tokens` is an upper limit on generated tokens, not an exact output length. It helps control cost, latency and response length, but a small limit may truncate the response. Tokens are not necessarily words.

The context window is the model's overall capacity for processing context; it is different from the generation limit.

### Timeout and retries
These control request behavior, not token generation. A timeout prevents indefinite waiting. With `max_retries=2`, an eligible failure may lead to two additional attempts after the initial request. Temporary server errors may be retryable; an invalid API key should not be repeatedly retried.

### Model selection
Choose a model based on quality, latency, cost, capabilities (tools, images, structured output) and context window.

- Email classification: a smaller, faster model may be sufficient.
- Complex code debugging: a stronger reasoning model may be preferable.
- Large document analysis: sufficient context capacity and comprehension are important.

Choose the most cost-effective model that meets the task requirements and verify it through testing.

## Part 3 — Practical Concepts

### Model configuration experiment
`model_config.py` compares two instances of the same model using temperatures 0.1 and 1.0 with the same prompt and other settings. Lower temperature may produce more conventional responses; higher temperature may produce more diverse ones. Repeat the experiment because a single comparison is not conclusive. Creating multiple configured instances does not train new models.

### Token usage metadata
`response.usage_metadata` provides token consumption information from a model invocation.

| Field | Meaning |
|---|---|
| `input_tokens` | Tokens processed as input |
| `output_tokens` | Tokens generated by the model |
| `total_tokens` | Total token usage |

Some models also report reasoning token details. This metadata helps monitor resource consumption and estimate API costs.

### `init_chat_model()`
A LangChain factory function that creates and returns a chat model object based on the model identifier, provider and configuration. Unlike directly using `ChatGoogleGenerativeAI`, it handles the selection of the provider-specific class for us.

**Internal flow:** `init_chat_model()` → Identify provider → Resolve integration class → Forward configuration → Return initialized chat model → Ready for `invoke()`.

| Provider | `model_provider` value |
|---|---|
| Google | `google_genai` |
| OpenAI | `openai` |
| Anthropic | `anthropic` |

Switching providers requires the correct integration package, API credentials, model identifier and compatible configuration. Basic invocation logic can remain unchanged.

## Quick Revision Questions

1. How does a chat model differ from a completion model?
2. What is the difference between a model and a provider?
3. How does model abstraction simplify switching providers?
4. How do temperature and top-p differ?
5. Does `max_tokens` guarantee an exact output length?
6. How do timeout and retries differ from generation parameters?
7. What factors determine model selection?
8. How does `init_chat_model()` work, and why is token usage metadata useful?
