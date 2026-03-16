class UserException(Exception):
    """Base class for exceptions in this module."""
    pass

class UserAlreadyExistsException(UserException):
    def __init__(self):
        detail_message = {
            "message": "User already exists",
        }
        super().__init__(detail_message)

class UserNotFoundException(UserException):
    def __init__(self):
        detail_message = {
            "message": "Not found !",
        }
        super().__init__(detail_message)


class RoleException(Exception):
    """Base class for exceptions in this module."""
    pass


class RoleAlreadyExistsException(RoleException):
    def __init__(self):
        detail_message = {
            "message": "Role already exists",
        }
        super().__init__(detail_message)


class RoleNotFoundException(RoleException):
    def __init__(self):
        detail_message = {
            "message": "Role not found !",
        }
        super().__init__(detail_message)