from fastapi import Depends, HTTPException, status
from src.auth.controllers import AuthController
from src.users.models import User, Role



AuthCtrl = AuthController()

def require_role(required_roles: list[Role]):
    def role_checker(current_user: User = Depends(AuthCtrl.get_current_user)):
        if current_user.role_code not in required_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
        return current_user
    return role_checker
