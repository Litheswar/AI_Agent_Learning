from dataclasses import dataclass
from day10.Software_Assist.database import USERS

@dataclass(frozen=True)
class UserContext:
    user_id: str
    
def has_permission(user_id: str, project_id: str, action: str) -> bool:
    user = USERS.get(user_id)
    
    if user is None:
        return False

    role = user["role"]

    if action not in ["read", "write"]:
        return False

    if role == "admin":
        return True

    if project_id not in user["projects"]:
        return False

    if role == "developer":
        return True

    if role == "viewer" and action == "read":
        return True

    return False
