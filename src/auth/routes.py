from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks

from sqlalchemy.orm import Session

from core.database import get_db
from src.functions.exceptions import UserAlreadyExistsException
from src.auth.schemas import RegisterIn, LoginIn, TokenResponse, RefreshIn
from src.auth.schemas import OTPVerify, OTPRequest
from src.users.controllers import UserController
from src.users.models import User
from src.auth.controllers import AuthController, OTPController


router = APIRouter()

UserCtrl = UserController()
AuthCtrl = AuthController()
OtpCtrl = OTPController()





@router.post("/register/otp/send")
async def register_send_otp(payload: OTPRequest, db: Session = Depends(get_db)):
    """Génère et envoie un OTP par email."""

    try:
        OtpCtrl.can_register(db, payload.email)
        return dict(message="OTP sent successfully")

    except UserAlreadyExistsException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to send code OTP !") from e


@router.post("/register/otp/resend", tags=["Auth"])
async def resend_otp_code(payload: OTPRequest, db: Session = Depends(get_db)):
    """Renvoyer un nouveau code OTP si le délai est respecté."""

    # 1. Vérifier si l'utilisateur peut renvoyer (Rate Limit)
    if not OTPController.can_resend_otp(db, payload.email):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Please wait 60 seconds before requesting a new code."
        )

    # 2. Générer le nouveau code
    new_code = OTPController.generate_otp(db, payload.email)
    OtpCtrl.send_otp(payload.email, new_code)

    # DEBUG: Simuler l'envoi d'email
    print(f"DEBUG: NEW OTP for {payload.email} is {new_code}")

    return {"message": "A new OTP code has been sent to your email."}


@router.post("/register/otp/verify", response_model=TokenResponse, tags=["Auth"])
async def verify_otp_and_register_user(payload: OTPVerify, db: Session = Depends(get_db)):
    """Vérifie l'OTP et crée l'entrée utilisateur vide si valide."""

    is_valid = OtpCtrl.verify_otp(db, payload.email, payload.code)

    if not is_valid:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")

    user = UserCtrl.create_user(db, payload)

    return AuthCtrl.create_pair_and_store(db, user)





@router.post("/login", tags=["Auth"], response_model=TokenResponse)
async def login(data: LoginIn, db: Session = Depends(get_db)):
    user = AuthCtrl.authenticate_user(db, data.email, data.password)
    return AuthCtrl.create_pair_and_store(db, user)


@router.get("/me", response_model=dict, tags=["Auth"])
async def me(current_user: User = Depends(AuthCtrl.get_current_user)):
    return {"id": current_user.id, "first_name": current_user.first_name, "email": current_user.email}