from langchain.tools import tool, ToolRuntime

from day10.Software_Assist.database import TESTS
from day10.Software_Assist.permissions import UserContext, has_permission


@tool
def get_failed_tests(runtime: ToolRuntime[UserContext]) -> list[dict]:
    """Retrieve failed tests from projects the current user can access."""

    user_id = runtime.context.user_id

    results = []

    for test_id, test in TESTS.items():

        if not has_permission(user_id,test["project_id"],"read"):
            continue

        if test["status"] == "Failed":
            results.append({
                "test_id": test_id,
                **test
            })

    return results


@tool
def get_test_details(test_id: str, runtime: ToolRuntime[UserContext]) -> dict:
    """Retrieve details of a specific software test."""

    user_id = runtime.context.user_id

    test = TESTS.get(test_id)

    if test is None or not has_permission(user_id,test["project_id"],"read"):
        return {
            "success": False,
            "error": "TEST_NOT_FOUND_OR_ACCESS_DENIED"
        }

    return {
        "success": True,
        "test_id": test_id,
        **test
    }


@tool
def resolve_test(test_id: str, runtime: ToolRuntime[UserContext]) -> dict:
    """Mark a failed test issue as resolved when authorized."""

    user_id = runtime.context.user_id

    test = TESTS.get(test_id)

    if test is None or not has_permission(user_id,test["project_id"],"write"):
        return {
            "success": False,
            "error": "TEST_NOT_FOUND_OR_ACCESS_DENIED"
        }

    if test["status"] != "Failed":
        return {
            "success": False,
            "error": "TEST_IS_NOT_FAILED"
        }

    test["status"] = "Resolved"

    return {
        "success": True,
        "test_id": test_id,
        "status": test["status"]
    }
