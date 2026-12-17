
USERS = {
    "U101": {
        "name": "Arun",
        "role": "developer",
        "projects": ["P101"]
    },
    "U102": {
        "name": "Kumar",
        "role": "developer",
        "projects": ["P102"]
    },
    "U103": {
        "name": "Priya",
        "role": "admin",
        "projects": ["P101", "P102"]
    },
    "U104": {
        "name": "Divya",
        "role": "viewer",
        "projects": ["P101"]
    }
}


TESTS = {
    "T101": {
        "project_id": "P101",
        "name": "User login",
        "status": "Passed",
        "error": None
    },
    "T102": {
        "project_id": "P101",
        "name": "User registration",
        "status": "Failed",
        "error": "HTTP 500 Internal Server Error"
    },
    "T103": {
        "project_id": "P102",
        "name": "Account balance",
        "status": "Passed",
        "error": None
    },
    "T104": {
        "project_id": "P102",
        "name": "Fund transfer",
        "status": "Failed",
        "error": "Transaction timeout"
    }
}
