from langchain.tools import tool

# @tool 
# def multiply(a: int, b: int) -> int:
#     """Multiply two integers."""
#     return a*b


# Customizing tool names and descriptions 
@tool(
    "multiply_numbers", # Tool name is multiply_numbers not multiply from here on..
    description="Calculate the product of two integers."
) 
def multiply(a: int, b: int) -> int:
    """Multiply two integers."""
    return a*b

print("Object type:", type(multiply).__name__)
print("Tool name:", multiply.name)
print("Description:", multiply.description)
print("Arguments:", multiply.args)

res = multiply.invoke({"a": 5, "b":10})

print("Result: ", res)


@tool
def calculate_total(price:float, quantity: int)-> float:
    """Calculate the total product price."""
    return price*quantity

print(
    calculate_total.args_schema.model_json_schema()
)
# But this is insufficient for type validation so, we use custom argument schemas.