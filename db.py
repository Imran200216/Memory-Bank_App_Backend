import firebase_admin
from firebase_admin import credentials
import boto3
import logging

logger = logging.getLogger(__name__)

# 🔹 Firebase init
try:
    cred = credentials.Certificate("serviceKey.json")
    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred)
        logger.debug("✅ Firebase initialized successfully.")
    else:
        logger.debug("⚠️ Firebase already initialized, skipping re-init.")
except Exception as e:
    logger.error(f"❌ Firebase initialization failed: {e}")

# 🔹 DynamoDB init
try:
    dynamodb = boto3.resource("dynamodb", region_name="ap-south-1")
    users_table = dynamodb.Table("Users")
    users_table.table_status
    logger.debug("✅ DynamoDB initialized successfully. Connected to 'Users' table.")
except Exception as e:
    logger.error(f"❌ DynamoDB initialization failed: {e}")
    users_table = None
