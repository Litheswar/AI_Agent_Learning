from langchain.tools import tool
from pydantic import BaseModel, Field
from .order_database import ORDERS

class OrderInput(BaseModel):
    order_id : str = Field(
        pattern=r"^ORD[0-9]{3}$",
        description="Order ID, for example ORD101"
    )
    
@tool("get_order_status", args_schema=OrderInput)
def get_order_status(order_id: str) -> dict:
    """Retrieve the product, amount and current status of an order."""
    
    order = ORDERS.get(order_id)
    if order is None:
        return {
            "success": False,
            "error": "ORDER_NOT_FOUND"
        }
        
    return {
        "success": True,
        "order_id": order_id,
        "product": order["product"],
        "amount": order["amount"],
        "status": order["status"]
    }


@tool(args_schema=OrderInput)
def calculate_refund(order_id: str) -> dict:
    """Calculate the eligible refund for cancelling a processing order."""

    order = ORDERS.get(order_id)

    if order is None:
        return {
            "success": False,
            "error": "ORDER_NOT_FOUND"
        }

    if order["status"] != "Processing":
        return {
            "success": False,
            "error": "REFUND_NOT_ELIGIBLE"
        }

    return {
        "success": True,
        "order_id": order_id,
        "refund_amount": order["amount"]
    }


@tool(args_schema=OrderInput)
def cancel_order(order_id: str) -> dict:
    """Cancel an existing order only if its status is Processing."""

    order = ORDERS.get(order_id)

    if order is None:
        return {
            "success": False,
            "error": "ORDER_NOT_FOUND"
        }

    if order["status"] != "Processing":
        return {
            "success": False,
            "error": "CANCELLATION_NOT_ALLOWED"
        }

    order["status"] = "Cancelled"

    return {
        "success": True,
        "order_id": order_id,
        "status": "Cancelled"
    }
