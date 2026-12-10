# Day 6 — Tools and Custom Tool Development

**Phase 2: Tools and Modern Agents | Day 6 of 56**

## Learning objectives

- Understand why LLM-powered applications need tools and how tool execution works.
- Convert Python functions into LangChain tools using the `@tool` decorator.
- Design meaningful tool names, descriptions and argument schemas.
- Validate tool inputs using Pydantic and enforce business rules separately.
- Develop read-only and write tools, return structured results and test their behavior independently.

## Part 1 — Understanding tools

### What is a tool?

A tool is a function or capability exposed to an AI application that allows it to retrieve information or perform operations beyond the model's normal response generation. Tools may access external systems or perform local operations such as calculations.

An LLM can understand a request for a customer's current order status, but it cannot independently retrieve the actual record without access to the relevant system. A tool provides that capability.

### Components of a tool

| Component | Purpose |
|---|---|
| Name | Identifies the tool. |
| Description | Explains what the tool does and when it should be selected. |
| Argument schema | Defines expected input fields, types and constraints. |
| Implementation | Contains the actual operation executed by the application. |

### Tool execution lifecycle

1. The user submits a request.
2. The model receives descriptions of available tools and decides whether a tool is appropriate.
3. The model generates a structured tool call containing the tool name and arguments.
4. The application runtime validates and executes the selected tool, subject to permissions.
5. The tool returns its result.
6. The result can be sent back to the model to generate a final response or make another decision.

**Important:** The LLM requests tool execution; the application executes the function. Today we execute tools manually. Model-driven tool calling is covered on Day 7.

### Types of tools

| Type | Purpose | Example |
|---|---|---|
| Computation | Calculate or process data | Calculate a total price |
| API | Interact with an external service | Retrieve weather information |
| Database | Read or modify records | Retrieve an order |
| Retrieval | Search documents or knowledge bases | Find relevant document passages |
| Action | Perform an operation affecting another system | Cancel an order or send an email |

### Read-only versus write tools

Read-only tools retrieve information without intentionally modifying external data. Write tools create, update or delete data or perform external actions. Read-only tools still require access controls because they may expose sensitive information. Write tools additionally need safeguards against unauthorized or unintended changes, including approvals where appropriate.

### Runnable versus tool

| Feature | RunnableLambda | LangChain tool |
|---|---|---|
| Wraps Python functions | Yes | Yes |
| Standard execution with `invoke()` | Yes | Yes |
| Pipeline composition | Yes | Yes |
| Model-facing tool metadata | Not its primary purpose | Yes |
| Designed for model-driven tool selection | No | Yes |

All LangChain tools implement the Runnable interface, but not every Runnable is a tool. A Runnable standardizes execution; a tool additionally exposes a capability in a form suitable for model-driven selection.

### Chain versus agent

In the LCEL chains studied on Day 5, the developer defines the processing sequence. In a typical tool-calling agent, the model can select among available tools at runtime. Providing tools alone does not create a complete agent: a runtime must process tool calls, enforce permissions and return results.

## Part 2 — Custom tools and argument schemas

### The tool decorator

A decorator wraps or transforms a Python function without requiring changes to its original operation. LangChain's `@tool` decorator converts an ordinary function into a tool object, typically a `StructuredTool` for the functions used today.

LangChain uses the function name, docstring and parameter type hints to construct tool metadata and infer an argument schema. The original function remains the implementation executed by the tool. Applying the decorator replaces the function's name binding with the tool object.

The decorator syntax and explicitly applying the `tool` function are equivalent approaches for these examples.

### Tool metadata and execution

| Attribute or method | Purpose |
|---|---|
| `name` | Model-facing tool identifier |
| `description` | Explanation of the tool's responsibility |
| `args` | Argument properties |
| `args_schema` | Argument schema used for validation |
| `model_json_schema()` | Inspect the JSON Schema of a Pydantic schema class |
| `invoke()` | Execute the tool with supplied input |

Tools with multiple named parameters can be invoked using a dictionary of argument names and values. The arguments are validated before the original function body runs. No LLM or API key is needed for direct execution of today's local tools.

### Tool names and descriptions

By default, the function name becomes the tool name and the docstring supplies its description. Both can be customized. The Python variable name and model-facing tool name need not be identical.

A good description identifies the operation, when it is useful and the information it requires. For example, a description that explains that an order-status tool retrieves an existing order by its ID is more useful than simply saying it gets data.

Descriptions guide model behavior but do not enforce authorization or guarantee correct tool selection.

### Automatic and custom argument schemas

Automatic schema generation uses function parameter annotations to infer expected input fields and types. It is convenient for simple tools, but type correctness alone does not enforce business constraints. For instance, a negative quantity can still be an integer.

A custom schema is a Pydantic `BaseModel` class supplied through the decorator's `args_schema` parameter. It allows developers to define additional constraints and field descriptions. In today's examples, schema field names correspond to function parameter names.

| Pydantic constraint | Meaning |
|---|---|
| `gt` | Greater than a value |
| `ge` | Greater than or equal to a value |
| `le` | Less than or equal to a value |
| `min_length` | Minimum string or collection length |
| `pattern` | Required regular-expression pattern |
| `description` | Explains a field's meaning |

For the total-price tool, the price must be greater than zero and quantity must be at least one. Invalid arguments raise a `ValidationError` under the default behavior used in our examples, before the function body executes. A return type annotation does not automatically validate tool output.

### Structured output versus tool argument schema

| Aspect | Structured output (Day 4) | Tool argument schema (Day 6) |
|---|---|---|
| Purpose | Validate the model's structured response | Validate inputs to a tool |
| Configuration | `with_structured_output()` | `args_schema` |
| Validation stage | Before using the parsed model response | Before executing the tool function |
| Result | Structured model response | Result of the tool operation |

## Part 3 — Customer support tool implementation

### Project architecture and files

The application invokes tools, which validate arguments, apply business rules and interact with a shared simulated database. The database is an in-memory Python dictionary, not PostgreSQL.

| File | Responsibility |
|---|---|
| `basic_tool.py` | Basic multiplication tool and metadata inspection |
| `validated_tool.py` | Custom Pydantic schema and total-price calculation |
| `discount_tool.py` | Independent discount validation exercise |
| `order_database.py` | Simulated order records |
| `customer_tools.py` | Customer support tools and reusable input schema |
| `test_customer_tools.py` | Assertion-based behavior and state verification |

### Initial database

| Order ID | Product | Amount (INR) | Status |
|---|---|---:|---|
| ORD101 | Laptop | 55,000 | Processing |
| ORD102 | Headphones | 2,500 | Shipped |
| ORD103 | Keyboard | 1,500 | Delivered |

The demonstration policy permits cancellation only for processing orders, which are eligible for a full refund.

### Implemented tools

| Tool | Responsibility | Type |
|---|---|---|
| `get_order_status` | Retrieve product, amount and current status | Read-only |
| `calculate_refund` | Calculate the eligible refund for a processing order | Read-only |
| `cancel_order` | Change an eligible order's status to Cancelled | Write |

Calculating a refund does not issue a refund or transfer money. Cancellation changes only the simulated order status.

### Reusable order input schema

The `OrderInput` schema validates the order ID using the pattern `^ORD[0-9]{3}$`: the string must start with ORD, contain exactly three digits and end there. A correctly formatted ID does not necessarily identify an existing order.

### Input validation versus business validation

Input validation checks types, formats and constraints. Business validation checks the requested operation against application rules and current records.

| Input | Schema validation | Business outcome for cancellation |
|---|---|---|
| 123 | Fails | Function body not executed |
| ORD999 | Passes | Order not found |
| ORD102 | Passes | Shipped order cannot be cancelled |
| ORD101 | Passes | Cancellation initially allowed |

The dictionary's `get()` method returns `None` for a missing key, allowing the tools to handle nonexistent orders without a `KeyError`.

### Shared mutable state

The local order variable refers to the same nested dictionary stored in the simulated database. Updating its status changes the underlying record rather than a separate copy. Consequently, a subsequent status lookup observes the cancellation. The data is not persistent across process restarts.

### Structured tool responses and error handling

The tools return dictionaries with a `success` flag and relevant result fields or an error identifier. This makes responses easier for application components to process than unstructured natural-language messages.

| Error | Meaning |
|---|---|
| `ValidationError` | Input fails schema validation |
| `ORDER_NOT_FOUND` | Correctly formatted order ID is absent |
| `REFUND_NOT_ELIGIBLE` | Order does not satisfy the refund policy |
| `CANCELLATION_NOT_ALLOWED` | Order is not in Processing status |

Returning a dictionary does not automatically validate the output schema. A separate Pydantic output model could provide that guarantee.

### Testing and reliability

An assertion checks a condition and raises an `AssertionError` when it is false. Today's test script checks both returned responses and actual application state.

| Test | Expected behavior |
|---|---|
| 1 | Retrieve an existing processing order |
| 2 | Handle a nonexistent order |
| 3 | Calculate the correct refund amount |
| 4 | Cancel an eligible order |
| 5 | Verify the order status actually changed |
| 6 | Reject cancellation of a shipped order |
| 7 | Reject an invalid order ID format |
| 8 | Reject duplicate cancellation |

A tool reporting success is not proof that the intended state change occurred. Verify the actual underlying data after write operations. This is a foundational reliability principle for the future AgentTest capstone.

### Security and production considerations

- Give each tool a single, clearly defined responsibility.
- Use precise names, descriptions and parameter annotations.
- Validate inputs and enforce business rules before modifying data.
- Enforce authentication, authorization and order ownership separately from schema validation.
- Do not treat model-generated tool calls as automatically authorized.
- Test successful operations, invalid inputs, business failures and actual state changes.

The current implementation is a learning prototype. It lacks persistent storage, authentication, ownership checks, concurrency protection and real refund processing. Tests share mutable data and depend on execution order. These limitations must be addressed before production use.

## Independent exercises

### Discount tool

Develop `calculate_discounted_price` with a positive price and a discount between 0 and 100 inclusive. Test normal discounts, zero discount, full discount, negative price and discount above 100.

### Delivery address tool

Develop `update_delivery_address` with a valid order ID and an address of at least ten characters. Require an existing processing order, update the stored address and return a structured result. Test valid updates, malformed addresses, missing orders and shipped orders. Verify that the address was actually stored.

## Revision checklist

- [ ] Explain why tools are necessary and who executes them.
- [ ] Distinguish tools from ordinary functions and Runnables.
- [ ] Explain how the decorator generates tool metadata.
- [ ] Distinguish inferred schemas from custom schemas.
- [ ] Explain input validation, business validation and authorization.
- [ ] Distinguish read-only tools from write tools.
- [ ] Explain structured tool responses and error handling.
- [ ] Verify successful and failed operations, including actual state changes.

## Day 6 status and next steps

Parts 1 and 2 checkpoint assessments are complete. Part 3 lesson coverage is complete; its final checkpoint, independent exercises and actual local test execution remain unverified.

**Day 7 — Tool Calling and Execution:** expose tools to a chat model using `bind_tools()`, inspect `AIMessage.tool_calls`, execute selected tools and return results through `ToolMessage`.

## Reference

- [LangChain — Tools documentation](https://docs.langchain.com/oss/python/langchain/tools)
