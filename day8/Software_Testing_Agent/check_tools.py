
from day8.Software_Testing_Agent.testing_tools import (
    get_test_summary,
    get_failed_tests,
    get_test_details
)

from pydantic import ValidationError


summary = get_test_summary.invoke({})

assert summary["total"] == 5
assert summary["passed"] == 3
assert summary["failed"] == 2
assert summary["pass_percentage"] == 60.0

print("Summary test passed")


failed = get_failed_tests.invoke({})

assert len(failed) == 2
assert {test["test_id"] for test in failed} == {
    "T102", "T104"
}

print("Failed tests retrieval passed")


details = get_test_details.invoke({
    "test_id": "T102"
})

assert details["success"] is True
assert details["status"] == "Failed"

print("Test details retrieval passed")


missing = get_test_details.invoke({
    "test_id": "T999"
})

assert missing["success"] is False

print("Missing test handling passed")


try:
    get_test_details.invoke({
        "test_id": "123"
    })

except ValidationError:
    print("Invalid input handling passed")

else:
    raise AssertionError("Expected ValidationError")


print("\nAll checks passed!")
