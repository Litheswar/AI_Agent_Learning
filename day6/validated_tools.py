from langchain.tools import tool
from pydantic import BaseModel, Field, ValidationError

class PriceInput(BaseModel):
    price:float = Field(gt=0, description="Price of 1 product")
    
    quantity: int = Field(ge=1, description="Number of products")
    

@tool(args_schema=PriceInput)
def calculate_total(price:float, quantity:int) -> float:
    """Calculate the total price of purchased products."""
    return price*quantity

try:
    res = calculate_total.invoke({"price": 100, "quantity": 5})
    print("total: ", res)
    
except ValidationError as err:
    print("Invalid input: ", err)