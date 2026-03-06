from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy.orm import Session

from .exceptions import UserAlreadyExistsException
from core.database import get_db
from .controllers import UserController
from .schemas import UserOut, UserCreate, UserUpdateProfile

router = APIRouter()




@router.post("/", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(new_user: UserCreate, db: Session = Depends(get_db)):
    """Create a new user."""
    try:
        controller = UserController()
        user = controller.create_user(db, new_user)
        return user

    except UserAlreadyExistsException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user !",
        ) from e


@router.get("/", response_model=list[UserOut], status_code=status.HTTP_200_OK)
def read_users(db: Session = Depends(get_db), is_active: bool = None):
    """Retrieve all users."""
    return UserController().get_all_users(db, is_active)


@router.get("/{user_id}", response_model=UserOut, status_code=status.HTTP_200_OK)
def read_user(db: Session = Depends(get_db), user_id: str = None):
    user = UserController().get_user_by_identifier(db, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.put("/complete-profile/{user_id}", response_model=UserOut)
def complete_profile(
        user_id: str,
        profile_in: UserUpdateProfile,
        db: Session = Depends(get_db)
):
    """Finalise l'inscription après validation OTP."""

    updated_user = UserController().update_user(db, user_id, profile_in)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found")

    return updated_user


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