
class AppBaseException(Exception):
    """Base class for exceptions in this app."""
    pass


class UserException(Exception):
    """Base class for exceptions in this module."""
    pass

class UserAlreadyExistsException(UserException):
    def __init__(self):
        #detail_message =
        super().__init__("Email already in use.")

class UserNotFoundException(UserException):
    def __init__(self):
        detail_message = "User not found !"
        super().__init__(detail_message)


class TooManyRequestException(UserException):
    def __init__(self):
        #detail_message =
        super().__init__(
            "Please wait 1 hour before requesting account creation again with this email," 
            " or click on “Request new OTP” to receive a new verification code."
        )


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


class InvalidPermissionCodeException(AppBaseException):
    def __init__(self, msg="Permission not valid !"):
        super().__init__(msg)




class RessourceNotFoundException(AppBaseException):
    def __init__(self, msg="Ressource not found !"):
        super().__init__(msg)

class RessourceAlreadyExistsException(AppBaseException):
    def __init__(self, ressource = None):
        super().__init__(f"Ressource already exists ! {ressource}")

class UnprocessableActionException(AppBaseException):
    def __init__(self, msg="Unprocessable action !"):
        super().__init__(msg)