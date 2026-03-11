import random
import hashlib
import string
import uuid
from datetime import datetime, timedelta
from typing import Tuple

from pydantic import EmailStr
from passlib.context import CryptContext

from jose import jwt, JWTError
from fastapi import HTTPException, status, Depends, BackgroundTasks
from fastapi.security import OAuth2PasswordBearer
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig

from sqlalchemy.orm import Session
from sqlalchemy import desc

from core.config import settings
from core.database import get_db
from core.extensions import send_email
from src.users.models import User
from src.auth.models import OTPCode




# On utilise un contexte léger pour les OTP (plus rapide que pour les passwords)
otp_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

def _now(): return datetime.utcnow()





class OTPController:

    def __init__(self):
        return


    @staticmethod
    def generate_otp(db: Session, email: str):
        # 1. Générer le code clair (6 chiffres)
        plain_code = f"{random.randint(100000, 999999)}"

        # 2. Hacher le code avant stockage
        hashed_code = otp_context.hash(plain_code)
        expires_at = _now() + timedelta(minutes=10)

        # 3. Invalider les anciens codes
        db.query(OTPCode).filter(OTPCode.email == email, OTPCode.is_used == False).update({"is_used": True})

        # 4. Sauvegarder le HASH
        db_otp = OTPCode(
            email=email,
            code=hashed_code,  # <-- On stocke le hash ici
            expires_at=expires_at
        )
        db.add(db_otp)
        db.commit()

        return plain_code  # On retourne le code clair pour l'envoyer par mail

    def send_otp(self, db: Session, email: EmailStr):
        """ Verifier si l'email n'existe pas dans la base et envoyer un code"""
        # 1. Rechercher l'utilisateur
        db_user = db.query(User).filter(User.email == email).first()

        # 2. Cas : Utilisateur déjà actif (Bloquer l'inscription)
        if db_user and db_user.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cet email est déjà associé à un compte actif."
            )

        # 3. Cas : Nouvel utilisateur OU Utilisateur inactif (Envoi de l'OTP)
        # Note : Si db_user est None, c'est une nouvelle inscription.
        # S'il existe mais is_active=False, on renvoie simplement l'OTP.

        otp = self.generate_otp(db, email)
        # Votre fonction d'envoi d'email
        send_email(
            to=email,
            subject="Validation de votre compte",
            content=f"Votre nouveau code de validation est : {otp}"
        )

    @staticmethod
    def verify_otp(db: Session, email: str, plain_code: str) -> bool:
        # On récupère le dernier code valide pour cet email
        db_otp = db.query(OTPCode).filter(
            OTPCode.email == email,
            OTPCode.is_used == False,
            OTPCode.expires_at > _now()
        ).order_by(OTPCode.created_at.desc()).first()

        if not db_otp:
            return False

        # Vérification du hash
        if otp_context.verify(plain_code, db_otp.code):
            db_otp.is_used = True
            db.commit()
            return True

        return False

    @staticmethod
    def can_resend_otp(db: Session, email: str) -> bool:
        """Vérifie si on peut renvoyer un code (anti-spam : 1 min d'attente)."""
        last_otp = db.query(OTPCode).filter(
            OTPCode.email == email
        ).order_by(desc(OTPCode.created_at)).first()

        if not last_otp:
            return True

        # Calculer le temps écoulé depuis le dernier code
        delta = _now() - last_otp.created_at
        return delta.total_seconds() > 60  # Attendre 60 secondes entre chaque envoi

    @staticmethod
    def resend_otp(db: Session, email: str):
        """Logique de renvoi de code."""
        if not OTPController.can_resend_otp(db, email):
            return None  # Trop tôt pour renvoyer

        # On invalide les anciens codes pour cet email
        db.query(OTPCode).filter(
            OTPCode.email == email,
            OTPCode.is_used == False
        ).update({"is_used": True})

        # On génère un nouveau code
        return OTPController.generate_otp(db, email)




class AuthController:
    def __init__(self):
        return


    @staticmethod
    def _decode_token(token: str) -> dict:
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            return payload
        except JWTError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    # à laisser pour le moment
    @staticmethod
    async def send_otp_email(email: EmailStr, otp : str, background_tasks: BackgroundTasks):

        # Configuration SMTP (ex: Gmail)
        conf = ConnectionConfig(
            MAIL_USERNAME="votre_email@gmail.com",
            MAIL_PASSWORD="votre_mot_de_passe_app",
            MAIL_PORT=587,
            MAIL_SERVER="smtp.gmail.com",
            MAIL_STARTTLS=True,
            MAIL_SSL_TLS=False,
            USE_CREDENTIALS=True
        )

        message = MessageSchema(
            subject="Votre code de validation",
            recipients=[email],
            body=f"Votre code OTP est : {otp}. Il expire dans 5 minutes.",
            subtype="plain"
        )
        fm = FastMail(conf)
        background_tasks.add_task(fm.send_message, message)  # Tâche asynchrone
        return otp

    def get_current_user(self, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
        payload = self._decode_token(token)
        if payload.get("type") != "access":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not an access token")
        user_id = int(payload.get("sub"))
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return user

    def authenticate_user(db: Session, username_or_email: str, password: str) -> User:
        user = db.query(User).filter((User.email == username_or_email) | (User.username == username_or_email)).first()
        if not user or not user.verify_password(password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect credentials")
        return user

    @staticmethod
    def create_access_token(subject: int, expires_delta: timedelta | None = None) -> Tuple[str, dict]:
        expire = _now() + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
        jti = str(uuid.uuid4())
        payload = {"sub": str(subject), "exp": expire, "jti": jti, "type": "access"}
        encoded_jwt = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt, {"jti": jti, "exp": expire}

    @staticmethod
    def create_refresh_token(subject: int, expires_delta: timedelta | None = None) -> Tuple[str, dict]:
        expire = _now() + (expires_delta or timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS))
        jti = str(uuid.uuid4())
        payload = {"sub": str(subject), "exp": expire, "jti": jti, "type": "refresh"}
        encoded_jwt = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt, {"jti": jti, "exp": expire}

    def create_pair_and_store(self, db: Session, user: User):
        access_token, _ = self.create_access_token(subject=user.id)
        refresh_token, refresh_meta = self.create_refresh_token(subject=user.id)
        self.store_refresh_token(db, user, refresh_token, refresh_meta["jti"], refresh_meta["exp"])
        return {"access_token": access_token, "refresh_token": refresh_token}

    @staticmethod
    def store_refresh_token(db: Session, user: User, refresh_token: str, jti: str, expires_at: datetime):
        token_hash = _hash_token(refresh_token)
        db_token = RefreshToken(
            jti=jti, token_hash=token_hash, user_id=user.id,
            expires_at=expires_at, revoked=False
        )
        db.add(db_token)
        db.commit()
        db.refresh(db_token)
        return db_token