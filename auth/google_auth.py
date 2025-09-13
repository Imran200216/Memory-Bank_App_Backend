from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import requests
import os
import logging

# Setup logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


router = APIRouter(prefix="/auth", tags=["🔐 Google Auth"])


# Read Firebase Web API Key inside the endpoint to ensure dotenv is loaded
def get_firebase_api_key():
    key = os.getenv("FIREBASE_WEB_API_KEY")
    if not key:
        raise RuntimeError("FIREBASE_WEB_API_KEY not set in .env")
    return key


# Pydantic model for request body
class GoogleSignInRequest(BaseModel):
    id_token: str  # Google ID token from client (frontend)


@router.post("/google_sign_in")
def google_sign_in(req: GoogleSignInRequest):
    try:
        FIREBASE_API_KEY = get_firebase_api_key()

        url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithIdp?key={FIREBASE_API_KEY}"

        payload = {
            "postBody": f"id_token={req.id_token}&providerId=google.com",
            "requestUri": "http://localhost",  # Can be anything, required by API
            "returnIdpCredential": True,
            "returnSecureToken": True,
        }

        response = requests.post(url, json=payload)

        if response.status_code != 200:
            logger.error(f"❌ Google sign-in failed: {response.json()}")
            raise HTTPException(
                status_code=response.status_code, detail=response.json()
            )

        data = response.json()
        logger.debug(f"✅ Google sign-in successful: {data}")

        return {
            "idToken": data.get("idToken"),
            "refreshToken": data.get("refreshToken"),
            "expiresIn": data.get("expiresIn"),
            "email": data.get("email"),
            "displayName": data.get("displayName"),
            "localId": data.get("localId"),
            "message": "✅ Google sign-in successful",
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


google_auth_router = router
