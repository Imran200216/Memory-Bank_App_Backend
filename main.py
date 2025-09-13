from fastapi import FastAPI
from dotenv import load_dotenv


#  ENV LOADING
load_dotenv()
from fastapi.middleware.cors import CORSMiddleware
import logging
from auth.email_auth import email_auth_router
from auth.google_auth import google_auth_router

# Setup logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)



app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(email_auth_router)
app.include_router(google_auth_router)
