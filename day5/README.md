# Day 5 — Runnables, LCEL and Chains

> Phase 1: LangChain Foundations | Day 5 of 56

## Learning objectives

- Understand the Runnable abstraction and its execution methods.
- Distinguish component creation from execution.
- Compose sequential and parallel pipelines using LCEL.
- Trace input and output types between components.
- Combine prompts, chat models, structured output and parsers in an application.

## 1. Runnable

**Definition:** A Runnable is a component that accepts input, performs an operation and returns output through a standard execution interface.

Think of a Java interface: different implementations expose the same method but perform different work. LangChain's Runnable is a Python abstraction with a similar purpose.

```text
Input → Runnable.invoke(input) → Output
```

A Runnable does not necessarily require an LLM. Prompt templates, chat models, output parsers, wrapped Python functions and composed chains can all be Runnables.

The common interface standardizes **how components are executed**, not their internal functionality or data types.

### Creation vs execution

```python
prompt = ChatPromptTemplate.from_messages([
    ("human", "Explain {topic}")
])
value = prompt.invoke({"topic": "Python"})
```

`from_messages()` creates the prompt template. `invoke()` executes it by formatting its input. No LLM request occurs during prompt formatting.

| Method | Responsibility | Replace with invoke()? |
|---|---|---|
| `from_messages()` / `from_template()` | Create prompt | No |
| `init_chat_model()` | Initialize model | No |
| `with_structured_output()` | Configure structured model | No |
| `format_messages()` | Format chat messages | Similar operation, different output type |
| Ordinary function call | Execute Python function | Yes, after wrapping |
| `model_dump()` | Convert Pydantic object to dict | No, not directly |
| `model_validate()` | Validate data | No, not directly |

`prompt.format_messages(topic="Python")` returns a list of messages. `prompt.invoke({"topic": "Python"})` returns a `ChatPromptValue`, which supports `.to_messages()`.

## 2. Standard execution methods

| Method | Purpose |
|---|---|
| `invoke(input)` | Execute one input and return its result |
| `batch([inputs])` | Execute multiple inputs and return a list of results |
| `stream(input)` | Yield output chunks as available |
| `ainvoke(input)` | Asynchronous invocation |
| `abatch([inputs])` | Asynchronous batch execution |
| `astream(input)` | Asynchronous streaming |

```python
response = model.invoke("Explain Java")
responses = model.batch(["Explain Java", "Explain Python", "Explain SQL"])
for chunk in model.stream("Explain Python"):
    print(chunk.text, end="", flush=True)
```

- One input is not necessarily one message: it may be a dictionary, list of messages, or another supported type.
- Batch execution can run independent inputs concurrently; results retain input order. It does not necessarily mean a single provider API request or lower token costs.
- Streaming improves perceived responsiveness, not necessarily total generation time. Some Runnables only yield a completed result.
- Async methods allow other asynchronous tasks to progress while waiting; `await` belongs inside an async context.

## 3. RunnableLambda

**Definition:** `RunnableLambda` wraps an ordinary Python function so it supports Runnable execution and composition.

File: `day5/runnable_basics.py`

```python
from langchain_core.runnables import RunnableLambda


def double_number(number: int) -> int:
    return number * 2


runnable = RunnableLambda(double_number)
print(runnable.invoke(5))          # 10
print(runnable.batch([1, 2, 3, 4])) # [2, 4, 6, 8]
```

Pass the function reference `double_number`, not `double_number()`. LangChain calls the function when the Runnable executes. No API key is needed here.

## 4. Chains and LCEL

**Chain:** Connected processing components that work together to complete a task.

**LCEL (LangChain Expression Language):** A way of composing Runnables into pipelines and managing data flow between them.

Without composition:

```python
value = prompt.invoke({"topic": "Java"})
response = model.invoke(value)
result = parser.invoke(response)
```

With LCEL:

```python
chain = prompt | model | parser
result = chain.invoke({"topic": "Java"})
```

The pipe operator `|` is customized through Python operator overloading (`__or__`). It constructs a pipeline rather than executing the model. Calling `invoke()` executes the pipeline.

**LCEL supports both sequential and parallel composition.** A composed chain is itself a Runnable.

## 5. RunnableSequence

**Definition:** Executes Runnables one after another, passing each output as the next input.

File: `day5/sequential_chain.py`

```python
from langchain_core.runnables import RunnableLambda, RunnableSequence


def double(number):
    return number * 2


def add_ten(number):
    return number + 10


def square(number):
    return number ** 2


step1 = RunnableLambda(double)
step2 = RunnableLambda(add_ten)
step3 = RunnableLambda(square)

chain = step1 | step2 | step3
# Equivalent explicit syntax:
# chain = RunnableSequence(step1, step2, step3)

print(type(chain).__name__) # RunnableSequence
print(chain.invoke(5))      # 400
```

Execution: `5 → double → 10 → add_ten → 20 → square → 400`.

The order matters: `double | square` with input 3 returns 36; `square | double` returns 18.

## 6. RunnableParallel

**Definition:** Sends the same input to multiple Runnables, executes branches concurrently where supported and collects their results into a dictionary.

File: `day5/parallel_chain.py`

```python
from langchain_core.runnables import RunnableLambda, RunnableParallel


def double(number):
    return number * 2


def square(number):
    return number ** 2


def add_ten(number):
    return number + 10


parallel = RunnableParallel(
    doubled=RunnableLambda(double),
    squared=RunnableLambda(square),
    added=RunnableLambda(add_ten)
)
print(parallel.invoke(5))
# {'doubled': 10, 'squared': 25, 'added': 15}
```

Each branch receives 5, not another branch's result. Keyword names become dictionary keys.

### Explicit and shorthand composition

```python
sequence = RunnableSequence(step1, step2)
sequence = step1 | step2

parallel = RunnableParallel(a=step1, b=step2)
combined = previous_step | {"a": step1, "b": step2}
```

The dictionary in the last example is converted into a RunnableParallel during composition. A standalone dictionary is not a Runnable. `previous_step` represents an existing Runnable whose output is compatible with both branches.

| Feature | RunnableSequence | RunnableParallel | batch() |
|---|---|---|---|
| Input | Previous step's output | Same input for all branches | Multiple inputs |
| Execution | Sequential | Concurrent branches | Repeated execution, often concurrent |
| Output | Last step's output | Dictionary | List |
| Example | Generate then summarize | Summarize and classify | Classify many reviews |

## 7. Data flow and StrOutputParser

**Definition:** `StrOutputParser` extracts text from a model response and returns a Python string.

```python
from langchain_core.output_parsers import StrOutputParser

chain = prompt | model | StrOutputParser()
result = chain.invoke({"topic": "Python"})
```

| Component | Input | Output |
|---|---|---|
| ChatPromptTemplate | Dictionary | ChatPromptValue |
| Chat model | ChatPromptValue / messages / string | AIMessage |
| StrOutputParser | AIMessage (or text) | String |
| Structured model with Pydantic schema | Supported model input | Pydantic object on success |
| RunnableLambda | Function-dependent | Function-dependent |

**Engineering rule:** Each component's output must be compatible with the next component's input. LCEL does not automatically repair incompatible data types.

A structured model already returns parsed data; do not append `StrOutputParser()` to a Pydantic result. Use `.model_dump()` or `.model_dump_json()` if conversion is needed.

## 8. Complete application — AI Interview Preparation Assistant

### Architecture

```mermaid
flowchart TD
    A[Input: domain and difficulty] --> B[Question prompt]
    A --> C[Preparation prompt]
    B --> D[Structured model]
    C --> E[Chat model]
    E --> F[StrOutputParser]
    D --> G[Result dictionary]
    F --> G
```

Two sequential chains execute inside a parallel component. The first generates exactly three schema-validated questions; the second generates preparation tips as text.

### Setup

Use the existing virtual environment and `.env` containing `GOOGLE_API_KEY`. If dependencies are missing, install them from the project root in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -U langchain langchain-google-genai python-dotenv pydantic
```

File: `day5/interview_assistant.py`

```python
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel
from langchain_core.exceptions import OutputParserException
from pydantic import BaseModel, Field, ValidationError

load_dotenv()


class InterviewQuestions(BaseModel):
    domain: str
    difficulty: str
    questions: list[str] = Field(min_length=3, max_length=3)


model = init_chat_model(
    "gemini-3.5-flash-lite",
    model_provider="google_genai",
    temperature=0.3
)
structured_model = model.with_structured_output(InterviewQuestions)

question_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a senior technical interviewer."),
    ("human", "Generate 3 {difficulty} interview questions for {domain}.")
])
preparation_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a technical interview mentor."),
    ("human", "Provide 3 preparation tips for a {difficulty} {domain} interview.")
])

question_chain = question_prompt | structured_model
preparation_chain = preparation_prompt | model | StrOutputParser()

interview_chain = RunnableParallel(
    interview=question_chain,
    preparation=preparation_chain
)

domain = input("Enter domain: ").strip()
difficulty = input("Enter difficulty: ").strip()
input_data = {"domain": domain, "difficulty": difficulty}

try:
    result = interview_chain.invoke(input_data)
    print("\n--- Interview Questions ---")
    for index, question in enumerate(result["interview"].questions, start=1):
        print(f"{index}. {question}")
    print("\n--- Preparation Tips ---")
    print(result["preparation"])
except (ValidationError, OutputParserException) as error:
    print("Invalid model response:", error)
```

Run: `python day5/interview_assistant.py`

The model identifier is retained from the course; substitute a supported Gemini model if needed. Live API execution has not been verified.

### Execution trace

1. User supplies `{"domain": "Java", "difficulty": "Beginner"}`.
2. RunnableParallel distributes the dictionary to both chains.
3. Each prompt formats its own instructions into a ChatPromptValue.
4. The question branch invokes the structured model and returns an InterviewQuestions object.
5. The preparation branch invokes the chat model and parses the AIMessage into a string.
6. RunnableParallel collects both results into a dictionary.
7. `result["interview"].questions` accesses the list inside the Pydantic object; `result["preparation"]` accesses the text.

Illustrative output:

```text
--- Interview Questions ---
1. What is the JVM?
2. Explain inheritance in Java.
3. What is a constructor?

--- Preparation Tips ---
1. Revise Java and OOP fundamentals.
2. Practice coding problems.
3. Review collections and exception handling.
```

## 9. Engineering considerations

- One chain invocation does not mean one LLM request. This application normally makes two model requests without retries.
- Parallelism may reduce latency, but both requests consume tokens and may incur cost. Provider rate limits can constrain concurrency.
- A failed branch can cause the entire parallel invocation to raise an exception. Partial results and independent recovery are not implemented here.
- The example catches validation and parsing errors, not all API, network, authentication or rate-limit errors.
- Pydantic enforces the question count, not factual correctness, relevance or uniqueness. The three preparation tips are requested by prompt, not schema-enforced.
- Keep API keys in `.env` and exclude that file from Git.

## 10. Practice and self-assessment

### Exercises

1. Wrap `calculate_square()` with RunnableLambda. Verify `invoke(5)` returns 25 and `batch([2, 4, 6])` returns `[4, 16, 36]`.
2. Compose add-five, multiply-by-three and subtract-two functions. Input 10 should return 43 sequentially and `{"added": 15, "multiplied": 30, "subtracted": 8}` in parallel.
3. Build `day5/learning_assistant.py`: accept topic and knowledge level, generate a text explanation and exactly three schema-validated quiz questions using two parallel chains.
4. Failure tests: omit a required prompt variable; instantiate the quiz schema with only two questions and observe validation failure.

### Revision questions (answers hidden)

<details><summary>1. Does every Runnable require an LLM?</summary>No. A prompt template or wrapped Python function can execute locally.</details>
<details><summary>2. Can invoke() replace from_messages()?</summary>No. Creation and execution are different operations.</details>
<details><summary>3. Does constructing a chain make an API call?</summary>No. Execution happens when invoked (or through another execution method).</details>
<details><summary>4. Is RunnableParallel outside LCEL?</summary>No. LCEL supports both sequence and parallel composition.</details>
<details><summary>5. Why can a sequence be passed into RunnableParallel?</summary>A RunnableSequence is itself a Runnable.</details>
<details><summary>6. What are the output types in prompt | model | StrOutputParser()?</summary>ChatPromptValue, AIMessage, then string.</details>
<details><summary>7. How many model requests do two parallel branches containing one model each normally make?</summary>Two, excluding retries. RunnableParallel returns a dictionary.</details>
<details><summary>8. What is the difference between batch and parallel?</summary>Batch runs one Runnable over multiple inputs; parallel runs multiple Runnables on the same input.</details>

## 11. Quick recall cheat sheet

```python
r = RunnableLambda(function)
r.invoke(value)
r.batch([value1, value2])
sequence = A | B | C
parallel = RunnableParallel(first=A, second=B)
combined = A | {"first": B, "second": C}
text_chain = prompt | model | StrOutputParser()
structured_chain = prompt | model.with_structured_output(Schema)
```

**Mental model:** Runnable = executable building block. LCEL = composition mechanism. Sequence = dependent steps. Parallel = independent branches. Chain = composed Runnable. Invoke = execute.

## References and progress

- [LangChain Python reference](https://reference.langchain.com/python/)
- [LangChain documentation](https://docs.langchain.com/oss/python/langchain/overview)

Day 5 lesson coverage is complete. Part 2 checkpoint: 3/3. Final practical assignment, execution checks and final assessment remain pending. Next: Day 6 — Tools and Custom Tool Development.
