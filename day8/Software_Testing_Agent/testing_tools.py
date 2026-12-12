
from langchain.tools import tool
from pydantic import BaseModel, Field

from day8.Software_Testing_Agent.test_database import TEST_RESULTS


class TestInput(BaseModel):
    test_id: str = Field(
        pattern=r"^T[0-9]{3}$",
        description="Test ID, for example T101"
    )


@tool
def get_test_summary() -> dict:
    """Retrieve total tests, passed tests, failed tests
    and overall pass percentage."""

    total = len(TEST_RESULTS)

    passed = sum(
        1 for test in TEST_RESULTS.values()
        if test["status"] == "Passed"
    )

    failed = sum(
        1 for test in TEST_RESULTS.values()
        if test["status"] == "Failed"
    )

    pass_percentage = (
        round((passed / total) * 100, 2)
        if total > 0 else 0.0
    )

    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "pass_percentage": pass_percentage
    }


@tool
def get_failed_tests() -> list[dict]:
    """Retrieve the IDs and names of all failed tests."""

    return [
        {
            "test_id": test_id,
            "name": test["name"]
        }
        for test_id, test in TEST_RESULTS.items()
        if test["status"] == "Failed"
    ]


@tool(args_schema=TestInput)
def get_test_details(test_id: str) -> dict:
    """Retrieve the status and error details of a specific test."""

    test = TEST_RESULTS.get(test_id)

    if test is None:
        return {
            "success": False,
            "error": "TEST_NOT_FOUND"
        }

    return {
        "success": True,
        "test_id": test_id,
        **test
    }
