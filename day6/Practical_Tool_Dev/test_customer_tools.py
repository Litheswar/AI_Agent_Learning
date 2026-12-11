from pydantic import ValidationError

from .customer_tools import (
    get_order_status,
    calculate_refund,
    cancel_order
)


# Test 1: Retrieve an existing order
result = get_order_status.invoke({
    "order_id": "ORD101"
})

assert result["success"] is True
assert result["status"] == "Processing"

print("Test 1 passed:", result)


# Test 2: Retrieve a nonexistent order
result = get_order_status.invoke({
    "order_id": "ORD999"
})

assert result["success"] is False
assert result["error"] == "ORDER_NOT_FOUND"

print("Test 2 passed:", result)


# Test 3: Calculate refund
result = calculate_refund.invoke({
    "order_id": "ORD101"
})

assert result["refund_amount"] == 55000

print("Test 3 passed:", result)


# Test 4: Cancel a processing order
result = cancel_order.invoke({
    "order_id": "ORD101"
})

assert result["success"] is True

print("Test 4 passed:", result)


# Test 5: Verify the actual database change
result = get_order_status.invoke({
    "order_id": "ORD101"
})

assert result["status"] == "Cancelled"

print("Test 5 passed:", result)


# Test 6: Attempt to cancel a shipped order
result = cancel_order.invoke({
    "order_id": "ORD102"
})

assert result["success"] is False
assert result["error"] == "CANCELLATION_NOT_ALLOWED"

print("Test 6 passed:", result)


# Test 7: Invalid order ID format
try:
    get_order_status.invoke({
        "order_id": "123"
    })

except ValidationError:
    print("Test 7 passed: Invalid order ID rejected")

else:
    raise AssertionError("Expected ValidationError")


# Test 8: Attempt duplicate cancellation
result = cancel_order.invoke({
    "order_id": "ORD101"
})

assert result["success"] is False

print("Test 8 passed:", result)

print("\nAll 8 tests passed!")
