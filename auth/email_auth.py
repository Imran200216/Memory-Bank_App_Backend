from fastapi import APIRouter, HTTPException
from firebase_admin import auth
from pydantic import BaseModel
import requests
import os
import logging
from db import users_table

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["🔐 Email Auth"])

FIREBASE_API_KEY = os.getenv("FIREBASE_WEB_API_KEY")


class SignUpRequest(BaseModel):
    userName: str
    userEmail: str
    userPassword: str


class SignInRequest(BaseModel):
    userEmail: str
    userPassword: str


class ResetPasswordSentLink(BaseModel):
    userEmail: str


# EMAIL SIGN UP
@router.post("/email_sign_up")
def email_sign_up(request: SignUpRequest):
    try:
        user = auth.create_user(
            email=request.userEmail,
            password=request.userPassword,
            display_name=request.userName,
        )
        return {
            "uid": user.uid,
            "email": user.email,
            "message": "✅ User created successfully",
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# EMAIL SIGN IN
@router.post("/email_sign_in")
def email_sign_in(email: str, password: str):
    try:
        url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FIREBASE_API_KEY}"
        payload = {"email": email, "password": password, "returnSecureToken": True}
        response = requests.post(url, json=payload)

        if response.status_code != 200:
            raise HTTPException(
                status_code=response.status_code, detail=response.json()
            )

        data = response.json()

        # Store minimal fields
        user_item = {
            "userUid": data.get("localId"),
            "userEmail": data.get("email"),
            "userName": data.get("displayName", ""),
        }
        if users_table:
            users_table.put_item(Item=user_item)

        return {
            "userUid": user_item["userUid"],
            "userEmail": user_item["userEmail"],
            "userName": user_item["userName"],
            "message": "✅ User signed in and stored in DynamoDB",
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# EMAIL RESET PASSWORD SENT LINK
@router.post("/email_reset_password_sent_link")
def email_reset_password_sent_link(request: ResetPasswordSentLink):
    try:
        url = f"https://identitytoolkit.googleapis.com/v1/accounts:sendOobCode?key={FIREBASE_API_KEY}"
        payload = {"requestType": "PASSWORD_RESET", "email": request.userEmail}
        response = requests.post(url, json=payload)

        if response.status_code != 200:
            raise HTTPException(
                status_code=response.status_code, detail=response.json()
            )

        return {
            "email": request.userEmail,
            "message": "✅ Password reset email sent successfully",
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


email_auth_router = router
