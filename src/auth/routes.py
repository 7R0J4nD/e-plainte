from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy.orm import Session

from core.dependencies import get_current_user
from core.database import get_db

from core.exceptions import UserAlreadyExistsException, TooManyRequestException, RessourceNotFoundException, UnprocessableActionException

from src.auth.schemas import LoginIn, TokenResponse, RefreshIn, ForgotPasswordRequest, ResetPasswordConfirm
from src.auth.schemas import OTPVerify, OTPRequest
from src.users.controllers import UserController
from src.users.models import User
from src.users.schemas import UserOut, UserUpdateProfile, PasswordChangeRequest, UserUpdateRequest
from src.auth.controllers import AuthController, OTPController


router = APIRouter()

UserCtrl = UserController()
AuthCtrl = AuthController()
OtpCtrl = OTPController()




@router.post("/register/otp/send", status_code=status.HTTP_200_OK)
async def register_send_otp(payload: OTPRequest, db: Session = Depends(get_db)):
    """
        Comments: \n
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
        Comments: \n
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


@router.post("/register/otp/verify", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def verify_otp_and_register_user(payload: OTPVerify, db: Session = Depends(get_db)):
    """
        Comments: \n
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


@router.post("/login", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def login(data: LoginIn, db: Session = Depends(get_db)):
    """
        Comments: \n
            Login. \n

        Args: \n
            data (LoginIn): login data. \n
            db (Session): Session object for the database. \n
        Returns: \n
            tokens: access and refresh token returned. \n
        Raises: \n
            RequestException: Incorrect credentials. \n
    """
    user = AuthCtrl.authenticate_user(db, data.email, data.password)
    return AuthCtrl.create_pair_and_store(db, user)


@router.post("/refresh", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def refresh(
        data: RefreshIn,
        db: Session = Depends(get_db)
):
    """
    Comments: \n
        Refresh authentication tokens using a Refresh Token Rotation strategy. \n
        This endpoint invalidates the old refresh token and issues a brand-new access/refresh token pair to the user. \n

    Args: \n
        data (RefreshIn): Request body containing the current refresh token. \n
        db (Session): Database session injected via FastAPI Depends. \n

    Returns: \n
        TokenResponse: A new set of Access and Refresh tokens. \n

    Raises: \n
        HTTPException (401): If the token is expired, invalid, or already revoked. \n
        HTTPException (404): If the associated user no longer exists. \n
    """

    db_token = AuthCtrl.verify_refresh_token_in_db(db, data.refresh_token)
    user = db.query(User).filter(User.id == db_token.user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User associated with token not found")

    AuthCtrl.revoke_refresh_token(db, db_token)  # rotation

    return AuthCtrl.create_pair_and_store(db, user)


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
        data: RefreshIn,
        db: Session = Depends(get_db)
):
    """
        Comments: \n
            Log out the user by revoking their refresh token. \n
            This endpoint invalidates the provided refresh token in the database,
            effectively ending the user's session. \n

        Args: \n
            data (RefreshIn): Request body containing the refresh token to revoke. \n
            db (Session): Database session. \n

        Returns: \n
            dict: A confirmation message upon successful revocation. \n

        Raises: \n
            HTTPException (401): If the refresh token is invalid or already revoked. \n
    """
    db_token = AuthCtrl.verify_refresh_token_in_db(db, data.refresh_token)
    AuthCtrl.revoke_refresh_token(db, db_token)

    return {"detail": "Successfully logged out and token revoked"}


@router.post("/logout-all", status_code=status.HTTP_200_OK)
async def logout_all(data: RefreshIn, db: Session = Depends(get_db)):
    """
        Comments: \n
            Log out the user from all active sessions and devices. \n
            This endpoint validates the current refresh token and then revokes
            EVERY refresh token associated with the user in the database. \n

        Args: \n
            data (RefreshIn): Request body containing a valid refresh token. \n
            db (Session): Database session. \n

        Returns: \n
            dict: A confirmation message indicating all sessions were closed. \n

        Raises: \n
            HTTPException (401): If the provided refresh token is invalid. \n
    """

    db_token = AuthCtrl.verify_refresh_token_in_db(db, data.refresh_token)
    AuthCtrl.revoke_all_user_tokens(db, db_token.user)

    return {"detail": "Successfully logged out from all devices"}


@router.get("/me", response_model=UserOut, status_code=status.HTTP_200_OK)
async def me(current_user: User = Depends(get_current_user)):
    """
        Comments: \n
            Retrieve user own profile by user token. \n

        Args: \n
            current_user (User): user profile. \n
        Returns: \n
            user(User): User object. \n
        Raises: \n
            HTTPException(Fail): Fail to load user. \n
    """

    try:
        return current_user
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to load current user ! {str(e)}"
        ) from e


@router.put("/me/complete-profile", response_model=UserOut, status_code=status.HTTP_200_OK)
async def complete_profile(
        profile_in: UserUpdateProfile,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
        Comments: \n
            Complete user sign up. \n

        Args: \n
            profile_in (UserUpdateProfile): user update profile information. \n
            db (Session): Session object for the database. \n
        Returns: \n
            updated_user(User): User profile. \n
        Raises: \n
            HTTPException(Not found): User not found. \n
    """
    updated_user = UserController().update_user_profile(db, current_user.id, profile_in)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found !")

    return updated_user


@router.put("/me/change-password", status_code=status.HTTP_200_OK)
async def change_my_password(
    data: PasswordChangeRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Permet à l'utilisateur connecté de modifier son mot de passe de manière sécurisée.
    """
    print(current_user.id)
    try:
        return UserCtrl.change_password(db, current_user=current_user, password_data=data)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except UnprocessableActionException as uae:
        raise HTTPException(status_code=400, detail=str(uae)) from uae

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update current user's password ! {str(e)}"
        ) from e


@router.put("/me/update-profile", status_code=status.HTTP_200_OK)
async def update_my_profile(
    data: UserUpdateRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Permet à l'utilisateur connecté de modifier son prénom et son nom.
    """
    try:
        return UserCtrl.update_user(db, current_user=current_user, profile_data=data)

    except RessourceNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e)) from e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update current user's password ! {str(e)}"
        ) from e


@router.post("/forgot-password", status_code=status.HTTP_200_OK)
async def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """
        Comments: \n
            Check if the email of the user who forgot his password exists, then send an OTP code to that email. \n

        Args: \n
            payload (ForgotPasswordRequest): ForgotPasswordRequest payload for request password reset. \n
            db (Session): Session object for the database. \n
        Returns: \n
            Text-mail: An OTP sent email. \n
        Raises: \n
            TooManyRequestException: Too many requests sent. \n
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


@router.post("/reset-password", status_code=status.HTTP_200_OK)
async def reset_password(payload: ResetPasswordConfirm, db: Session = Depends(get_db)):
    """
        Comments: \n
            Reset password. \n

        Args: \n
            payload (ResetPasswordConfirm): reset password payload. \n
            db (Session): Session object for the database. \n
        Returns: \n
            Confirmation: password reset successfully or not. \n
        Raises: \n
            UserNotFoundException: User not found. \n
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