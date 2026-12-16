
USERS = {
    "U101": {
        "name": "Arun",
        "role": "developer"
    },
    "U102": {
        "name": "Kumar",
        "role": "developer"
    },
    "U103": {
        "name": "Priya",
        "role": "admin"
    }
}


TEST_RESULTS = {
    "T101": {
        "name": "User login",
        "owner_id": "U101",
        "status": "Passed",
        "error": None
    },
    "T102": {
        "name": "User registration",
        "owner_id": "U101",
        "status": "Failed",
        "error": "HTTP 500"
    },
    "T103": {
        "name": "Account verification",
        "owner_id": "U102",
        "status": "Passed",
        "error": None
    },
    "T104": {
        "name": "Payment processing",
        "owner_id": "U102",
        "status": "Failed",
        "error": "Payment gateway timeout"
    }
}
