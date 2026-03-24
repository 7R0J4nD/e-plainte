from fastapi import FastAPI, HTTPException, BackgroundTasks, status
from pydantic import BaseModel, EmailStr
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig

import resend

from fastapi.middleware.cors import CORSMiddleware
from pydantic import EmailStr

from core.config import settings

def configure_cors(app):
    """Ajoute le middleware CORS à l'application FastAPI."""
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


def send_email(
        to : EmailStr = None, subject : str = None,
        html : str = None, content : str = None
):
    #onboarding @ resend.dev
    resend.api_key = settings.RESEND_API_KEY

    params: resend.Emails.SendParams = {
        "from": f"{settings.MAIL_TITLE} <{settings.EM_FROM}>",
        "to": [to],
        "subject": subject,
        "html": f"""
        <p> {content} </p>
        <strong>Test ok!</strong>
        """,
    }

    email = resend.Emails.send(params)

    print(email)

#delivered@resend.dev

#send_email()
