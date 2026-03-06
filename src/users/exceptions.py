class UserException(Exception):
    """Base class for exceptions in this module."""
    pass

class UserAlreadyExistsException(UserException):
    def __init__(self):
        detail_message = {
            "message": "User already exists",
        }
        super().__init__(detail_message)
