from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy.orm import Session

from core.database import get_db
from utilities.exceptions import UserAlreadyExistsException
from src.users.controllers import UserController
from src.users.schemas import UserOut, UserCreate, UserUpdateProfile

router = APIRouter()





@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(db: Session = Depends(get_db), user_id: str = None):
    """
    Supprime un utilisateur (Soft Delete par défaut).
    Retourne 204 No Content en cas de succès.
    """
    user_controller = UserController()
    success = user_controller.hard_delete_user(db, user_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found or already deleted"
        )

    # En 204 No Content, FastAPI ne renvoie pas de corps de réponse
    return None