from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy.orm import Session

from core.database import get_db
from utilities.exceptions import UserAlreadyExistsException, TooManyRequestException
from src.auth.schemas import LoginIn, TokenResponse, RefreshIn, ForgotPasswordRequest, ResetPasswordConfirm
from src.auth.schemas import OTPVerify, OTPRequest
from src.users.controllers import UserController
from src.users.models import User
from src.users.schemas import UserOut, UserUpdateProfile
from src.auth.controllers import AuthController, OTPController


router = APIRouter()

UserCtrl = UserController()
AuthCtrl = AuthController()
OtpCtrl = OTPController()




@router.post("/register/otp/send")
async def register_send_otp(payload: OTPRequest, db: Session = Depends(get_db)):
    """
        Generates and sends an OTP by email for the creation of a new account. \n

        Args: \n
            payload (OTPRequest): OTPRequest payload for the new account. \n
            db (Session): Session object for the database. \n
        Returns: \n
            Text-mail: An OTP sent email. \n
        Raises: \n
            UserAlreadyExistsException: Email already registered. \n
            TooManyRequestException: Too many requests sent. \n
            Exception: An error occurred while creating an account. \n
    """

    try:
        OtpCtrl.can_register(db, payload.email)
        return dict(message="OTP sent successfully.")

    except TooManyRequestException as e:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(e)
        ) from e

    except UserAlreadyExistsException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send code OTP ! {str(e)}"
        ) from e


@router.post("/register/otp/resend", status_code=status.HTTP_200_OK)
async def resend_otp_code(payload: OTPRequest, db: Session = Depends(get_db)):
    """
        Resend a new OTP if the waiting time has been respected. \n

        Args: \n
            payload (OTPRequest): OTPRequest payload for the new account. \n
            db (Session): Session object for the database. \n
        Returns: \n
            Text-mail: An OTP sent email. \n
        Raises: \n
            TooManyRequestException: Too many requests sent. \n
    """

    # Check if user can resend (Rate Limit)
    if not OTPController.can_resend_otp(db, payload.email):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Please wait 120 seconds before requesting a new code."
        )

    new_code = OTPController.generate_otp(db, payload.email)
    OtpCtrl.send_otp(payload.email, new_code)

    return {"message": "A new OTP code has been sent to your email."}


@router.post("/register/otp/verify", response_model=TokenResponse)
async def verify_otp_and_register_user(payload: OTPVerify, db: Session = Depends(get_db)):
    """
        Verifies the OTP and creates the user account if the code is valid. \n

        If the OTP is valid and within the allowed time window: \n
            - Creates an empty user account \n
            - Generates and returns an access/refresh token pair \n

        If the OTP is invalid or expired: \n
            - Returns a 400 error \n
            - The user may request a new OTP after the required waiting period \n

        Args: \n
            payload (OTPRequest): OTPRequest payload for the new account. \n
            db (Session): Session object for the database. \n
        Returns: \n
            Dict : Access and refresh tokens. \n
        Raises: \n
            HTTPException: Invalid or expired OTP \n

    """

    is_valid = OtpCtrl.verify_otp(db, payload.email, payload.code)

    if not is_valid:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")

    user = UserCtrl.create_user(db, payload)
    return AuthCtrl.create_pair_and_store(db, user)


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginIn, db: Session = Depends(get_db)):
    user = AuthCtrl.authenticate_user(db, data.email, data.password)
    return AuthCtrl.create_pair_and_store(db, user)


@router.post("/refresh", response_model=TokenResponse)
def refresh(
        data: RefreshIn,
        db: Session = Depends(get_db)
):
    db_token = AuthCtrl.verify_refresh_token_in_db(db, data.refresh_token)
    user = db.query(User).filter(User.id == db_token.user_id).first()
    AuthCtrl.revoke_refresh_token(db, db_token)  # rotation

    return AuthCtrl.create_pair_and_store(db, user)


@router.post("/logout")
def logout(
        data: RefreshIn,
        db: Session = Depends(get_db)
):
    db_token = AuthCtrl.verify_refresh_token_in_db(db, data.refresh_token)
    AuthCtrl.revoke_refresh_token(db, db_token)

    return {"detail": "Refresh token revoked"}


@router.post("/logout-all")
def logout_all(data: RefreshIn, db: Session = Depends(get_db)):
    db_token = AuthCtrl.verify_refresh_token_in_db(db, data.refresh_token)
    AuthCtrl.revoke_all_user_tokens(db, db_token.user)

    return {"detail": "Logged out from all devices"}


@router.get("/me", response_model=UserOut, tags=["Auth"])
async def me(current_user: User = Depends(AuthCtrl.get_current_user)):
    try:
        return current_user
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to load current user ! {str(e)}"
        ) from e


@router.put("/me/complete-profile", response_model=UserOut)
def complete_profile(
        profile_in: UserUpdateProfile,
        current_user: User = Depends(AuthCtrl.get_current_user),
        db: Session = Depends(get_db)
):
    """Finalise l'inscription après validation OTP."""

    updated_user = UserController().update_user_profile(db, current_user.id, profile_in)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found !")

    return updated_user


@router.post("/forgot-password", tags=["Auth"], status_code=status.HTTP_200_OK)
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """
    Étape 1: L'utilisateur a oublié son pass.
    On vérifie si l'email existe et on envoie un OTP.
    """
    user = UserCtrl.get_user_by_identifier(db, email=payload.email)

    if user:

        # On réutilise notre OTPController sécurisé (avec hachage).
        otp_code = OTPController.generate_otp(db, payload.email)

        if OTPController.can_resend_otp(db, payload.email, wait_until=1800):

            # todo: personnaliser le content de l'envoie de l'email, ce n'est pas un code de validation
            # todo: mais un code de réinitialisation
            OtpCtrl.send_otp(payload.email, otp_code)


    return {"message": "If this email exists, an OTP has been sent."}


@router.post("/reset-password", tags=["Auth"])
def reset_password(payload: ResetPasswordConfirm, db: Session = Depends(get_db)):
    """
    Étape 2: L'utilisateur soumet l'OTP et son nouveau mot de passe.
    """
    is_otp_valid = OTPController.verify_otp(db, payload.email, payload.otp_code)

    if not is_otp_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired OTP code."
        )

    # 3. Mettre à jour en base
    success = UserCtrl.reset_password(db, payload.email, payload.new_password)

    if not success:
        raise HTTPException(status_code=404, detail="User not found.")

    return {"message": "Password updated successfully. You can now login."}