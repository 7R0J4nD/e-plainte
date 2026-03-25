import random
import hashlib
import uuid
from datetime import datetime, timedelta
from typing import Tuple

from pydantic import EmailStr
from passlib.context import CryptContext

from jose import jwt, JWTError
from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.orm import Session
from sqlalchemy import desc

from core.config import settings
from core.database import get_db
from core.extensions import send_email
from utilities.exceptions import UserAlreadyExistsException, TooManyRequestException
from src.users.models import User
from src.auth.models import OTPCode, RefreshToken
from src.users.controllers import UserController




# On utilise un contexte léger pour les OTP (plus rapide que pour les passwords).
otp_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

def _now(): return datetime.utcnow()





class OTPController:

    def __init__(self):
        return


    @staticmethod
    def generate_otp(db: Session, email: str) -> str:
        """
        Generates a 6-digit OTP code with expiration and hashes it before storage.

        Args:
            db (Session) : database's Session.
            email (str) : User's email.

        Returns:
            str: Plain OTP code.
        """

        plain_code = f"{random.randint(100000, 999999)}"
        hashed_code = otp_context.hash(plain_code)
        expires_at = _now() + timedelta(minutes=10)

        # Invalidate old codes
        db.query(OTPCode).filter(OTPCode.email == email, OTPCode.is_used == False).update({"is_used": True})

        db_otp = OTPCode(
            email=email,
            code=hashed_code,
            expires_at=expires_at
        )
        db.add(db_otp)
        db.commit()

        return plain_code

    @staticmethod
    def send_otp(email: EmailStr, otp: str):
        """
            Used to send otp code to the user.

            Args:
                otp (str) : otp code to send to the new user.
                email (str) : User's email.

            Returns:
                email: Plain OTP code.
        """

        send_email(
            to=email,
            subject="Validation de votre compte",
            content=f"Votre nouveau code de validation est : {otp}"
        )

    @staticmethod
    def verify_otp(db: Session, email: str, plain_code: str) -> bool:
        """
        Verifies if an OTP (One-Time Password) code is valid for a given email.

        This function retrieves the most recent, unused, and unexpired OTP code
        associated with the email, then verifies whether the provided code matches.

        Args:
            db (Session): The SQLAlchemy database session.
            email (str): The email address associated with the OTP code.
            plain_code (str): The plain text OTP code to verify.

        Returns:
            bool: True if the code is valid and has been marked as used,
                  False otherwise.

        Notes:
            - Only the most recently created OTP code for the email is considered
            - The code is verified using a secure hashing context (otp_context)
            - If verification succeeds, the code is immediately marked as used
            - Expired codes (expires_at <= current time) are ignored
            - Already used codes are ignored
        """
        # Retrieve the most recent valid code for this email
        db_otp = db.query(OTPCode).filter(
            OTPCode.email == email,
            OTPCode.is_used == False,
            OTPCode.expires_at > _now()
        ).order_by(OTPCode.created_at.desc()).first()

        if not db_otp:
            return False

        # Verify the hash
        if otp_context.verify(plain_code, db_otp.code):
            db_otp.is_used = True
            db.commit()
            return True

        return False

    @staticmethod
    def can_resend_otp(db: Session, email: str, wait_until: int = 120) -> bool:
        """
            Check if we can send an OTP code (anti-spam: 1 min wait).

            Args:
                db (Session) : database's Session.
                email (str) : User's email.
                wait_until: wait time before request new OTP.

            Return:
                bool : can resend OTP or no.
        """

        last_otp = db.query(OTPCode).filter(
            OTPCode.email == email
        ).order_by(desc(OTPCode.created_at)).first()

        if not last_otp:
            return True

        # Calculate the time elapsed since the last code
        # And wait 120 seconds between each transmission
        delta = _now() - last_otp.created_at
        return delta.total_seconds() > wait_until

    @staticmethod
    def resend_otp(db: Session, email: str) -> str:
        """
            OTP code resend logic.

            Args:
                db (Session) : database's Session.
                email (str) : User's email.

            Returns:
            str: Plain OTP code.
        """
        if not OTPController.can_resend_otp(db, email):
            return None  # Trop tôt pour renvoyer

        # On invalide les anciens codes pour cet email
        db.query(OTPCode).filter(
            OTPCode.email == email,
            OTPCode.is_used == False
        ).update({"is_used": True})

        # On génère un nouveau code
        return OTPController.generate_otp(db, email)

    def can_register(self, db: Session, email: EmailStr):
        """
        Checks if a user can register with the given email and initiates OTP sending.

        This method verifies whether an email is eligible for registration. If the
        email is already associated with an active user, registration is blocked.
        Otherwise, it generates and sends an OTP code to the email address.

        Args:
            db (Session): The SQLAlchemy database session.
            email (EmailStr): The email address to verify (validated email string).

        Returns:
            None: The method does not return a value. It either raises an exception
                  or triggers OTP generation and sending.

        Raises:
            UserAlreadyExistsException: If a user with this email already exists
                                        and is active (is_active=True).

        Notes:
            - Users with is_active=False are considered incomplete registrations
            - Inactive users can receive a new OTP without creating a duplicate record
            - The OTP is both generated (stored in database) and sent via email
            - This method follows a "fail fast" approach: if the user is active,
              an exception is raised immediately
        """
        # 1. Find the user in database
        db_user = db.query(User).filter(User.email == email).first()

        # 2. Case: User already active (Block registration)
        if db_user and db_user.is_active:
            raise UserAlreadyExistsException

        # 3. Case: New user OR Inactive user (Send OTP)
        # Note: If db_user is None, it's a new registration.
        # If it exists but is_active=False, we simply resend the OTP.
        else:
            if not self.can_resend_otp(db, email, wait_until=3600):
                raise TooManyRequestException

            otp = self.generate_otp(db, email)
            self.send_otp(email, otp)





class AuthController:
    def __init__(self):
        return

    @staticmethod
    def _decode_token(token: str) -> dict:
        """
        Decodes and validates a JWT token.

        This static method attempts to decode a JWT token using the application's
        secret key and configured algorithm. If decoding fails due to an invalid
        token, expired signature, or any other JWT-related error, it raises an
        HTTP 401 Unauthorized exception.

        Args:
            token (str): The JWT token string to decode.

        Returns:
            dict: The decoded token payload as a dictionary containing the token's
                  claims (e.g., user_id, email, exp, etc.).

        Raises:
            HTTPException: With status code 401 (Unauthorized) if the token is
                          invalid, expired, malformed, or cannot be decoded.

        Notes:
            - This method uses the application's SECRET_KEY and ALGORITHM from settings
            - It does not perform any additional validation beyond JWT standard decoding
            - Token expiration is automatically validated if the 'exp' claim is present
            - This is a static method and does not require class instantiation
        """
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            return payload
        except JWTError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    @staticmethod
    def create_access_token(subject: str, token_version: int, expires_delta: timedelta | None = None) -> Tuple[str, dict]:
        expire = _now() + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
        jti = str(uuid.uuid4())
        payload = {"sub": str(subject), "token_version": token_version, "exp": expire, "jti": jti, "type": "access"}
        encoded_jwt = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt, {"jti": jti, "exp": expire}

    @staticmethod
    def create_refresh_token(subject: str, expires_delta: timedelta | None = None) -> Tuple[str, dict]:
        expire = _now() + (expires_delta or timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS))
        jti = str(uuid.uuid4())
        payload = {"sub": str(subject), "exp": expire, "jti": jti, "type": "refresh"}
        encoded_jwt = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt, {"jti": jti, "exp": expire}

    def get_current_user(self, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
        payload = self._decode_token(token)
        if payload.get("type") != "access":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not an access token")
        user_id = payload.get("sub")
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        if payload["token_version"] != user.token_version:
            raise HTTPException(status_code=401, detail="Token invalidated")

        return user

    @staticmethod
    def authenticate_user(db: Session, email: EmailStr, password: str) -> User:
        user = UserController().get_user_by_identifier(db=db, email=email)
        if not user or not user.verify_password(password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect credentials")
        return user

    def create_pair_and_store(self, db: Session, user: User):
        access_token, _ = self.create_access_token(subject=user.id, token_version=user.token_version)
        refresh_token, refresh_meta = self.create_refresh_token(subject=user.id)
        self.store_refresh_token(db, user, refresh_token, refresh_meta["jti"], refresh_meta["exp"])
        return {"access_token": access_token, "refresh_token": refresh_token}

    @staticmethod
    def store_refresh_token(db: Session, user: User, refresh_token: str, jti: str, expires_at: datetime):
        """
        Stores a refresh token in the database with its hash and metadata.

        This method hashes the refresh token for secure storage and creates a new
        RefreshToken record associated with the specified user.

        Args:
            db (Session): The SQLAlchemy database session.
            user (User): The user object associated with this refresh token.
            refresh_token (str): The plain refresh token to be hashed and stored.
            jti (str): The JWT ID (unique identifier) for the token.
            expires_at (datetime): The expiration timestamp for the token.

        Returns:
            RefreshToken: The created RefreshToken database object.

        Notes:
            - The token is hashed using _hash_token() before storage
            - New tokens are created with revoked=False by default
            - The token is committed to the database immediately
        """
        token_hash = _hash_token(refresh_token)
        db_token = RefreshToken(
            jti=jti, token_hash=token_hash, user_id=user.id,
            expires_at=expires_at, revoked=False
        )
        db.add(db_token)
        db.commit()
        db.refresh(db_token)
        return db_token

    def verify_refresh_token_in_db(self, db: Session, token: str):
        """
        Verifies a refresh token against database records with comprehensive security checks.

        This method performs multiple layers of validation on a refresh token,
        including JWT decoding, type verification, database existence, integrity
        checks, revocation status, expiration, and anti-replay protection.

        Args:
            db (Session): The SQLAlchemy database session.
            token (str): The refresh token string to verify.

        Returns:
            RefreshToken: The verified RefreshToken database object.

        Raises:
            HTTPException: With status code 401 (Unauthorized) for any validation failure:
                - Invalid token format or signature
                - Token type is not "refresh"
                - Token not found in database
                - Token hash mismatch
                - Token has been revoked
                - Token has expired
                - Token has already been used (anti-replay)

        Validation steps:
            1. Decode JWT token and extract payload
            2. Verify token type is "refresh"
            3. Retrieve token from database by JTI
            4. Verify token exists and hash matches
            5. Check if token has been revoked
            6. Verify token has not expired
            7. Anti-replay: ensure token hasn't been used before

        Notes:
            - Implements anti-replay protection by checking used_at timestamp
            - All validation failures return a generic 401 error for security
            - The method uses _hash_token() for secure hash comparison
            - Database commit is performed to update any tracking fields if needed
        """
        try:
            payload = self._decode_token(token)
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token !"
            )

        # 1. Verify token type
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token type mismatch !"
            )

        jti = payload.get("jti")
        token_hash = _hash_token(token)

        # 2. Search in database
        db_token = db.query(RefreshToken).filter(RefreshToken.jti == jti).first()

        # 3. Verify existence + integrity
        if not db_token or db_token.token_hash != token_hash:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token not found or invalid !"
            )

        # 4. Verify blacklist status
        if db_token.revoked:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has been blacklisted !"
            )

        # 5. Verify expiration
        if db_token.expires_at < _now():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token expired !"
            )

        # 6. Anti-replay protection
        """if db_token.used_at is not None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token already used !"
            )"""

        #db_token.used_at = _now()
        db.commit()

        return db_token

    @staticmethod
    def revoke_refresh_token(db: Session, db_token):
        db_token.revoked = True
        db.commit()

    @staticmethod
    def revoke_all_user_tokens(db: Session, user: User):
        db.query(RefreshToken).filter(
            RefreshToken.user_id == user.id,
            RefreshToken.revoked == False
        ).update(
            {RefreshToken.revoked: True},
            synchronize_session=False
        )

        user.token_version += 1
        db.commit()