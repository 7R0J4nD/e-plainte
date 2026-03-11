from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy.orm import Session

from core.database import get_db
from src.functions.exceptions import UserAlreadyExistsException
from src.auth.schemas import RegisterIn, LoginIn, TokenResponse, RefreshIn
from src.auth.schemas import OTPVerify, OTPRequest
from src.users.controllers import UserController
from src.users.schemas import UserOut
from src.auth.controllers import AuthController, OTPController


router = APIRouter()
user_ctrl = UserController()
auth_ctrl = AuthController()
otp_ctrl = OTPController()





@router.post("/register/otp/send")
def register_send_otp(payload: OTPRequest, db: Session = Depends(get_db)):
    """Génère et envoie un OTP par email."""

    try:

        otp_ctrl.send_otp(db, payload.email)
        return {"message": "OTP sent successfully"}

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send code OTP !",
        ) from e


@router.post("/register/otp/verify", response_model=UserOut, tags=["Auth"])
def verify_otp_and_register_user(payload: OTPVerify, db: Session = Depends(get_db)):
    """Vérifie l'OTP et crée l'entrée utilisateur vide si valide."""

    is_valid = otp_ctrl.verify_otp(db, payload.email, payload.code)

    if not is_valid:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")

    user = user_ctrl.create_user(db, payload)

    return user



"""@router.post("/register", response_model=TokenResponse)
def register(user_data: RegisterIn, db: Session = Depends(get_db)):
    #Create a new user.

    try:
        user = user_ctrl.create_user(db, user_data)
        return auth_ctrl.create_pair_and_store(db, user)

    except UserAlreadyExistsException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user !",
        ) from e"""


@router.post("/otp/resend", tags=["Auth"])
def resend_otp_code(payload: OTPRequest, db: Session = Depends(get_db)):
    """Renvoyer un nouveau code OTP si le délai est respecté."""

    # 1. Vérifier si l'utilisateur peut renvoyer (Rate Limit)
    if not OTPController.can_resend_otp(db, payload.email):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Please wait 60 seconds before requesting a new code."
        )

    # 2. Générer le nouveau code
    new_code = OTPController.generate_otp(db, payload.email)

    # DEBUG: Simuler l'envoi d'email
    print(f"DEBUG: NEW OTP for {payload.email} is {new_code}")

    return {"message": "A new OTP code has been sent to your email."}