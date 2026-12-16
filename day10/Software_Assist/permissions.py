
from dataclasses import dataclass

from day10.Software_Assist.test_database import USERS


@dataclass(frozen=True)
class UserContext:
    user_id: str
    role: str


def can_access_test(context: UserContext, owner_id: str) -> bool:

    user = USERS.get(context.user_id)

    if user is None:
        return False

    if user["role"] != context.role:
        return False

    if context.role == "admin":
        return True

    if context.role == "developer":
        return context.user_id == owner_id

    return False
