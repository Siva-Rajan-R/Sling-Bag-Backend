import jwt
import secrets
from fastapi.exceptions import HTTPException
from datetime import datetime,timezone,timedelta
import os
from icecream import ic
from dotenv import load_dotenv
load_dotenv()

ACCESS_TOKEN_KEY=os.getenv("ACCESS_TOKEN_KEY", "sling_bag_access_secret_key_default")
REFRESH_TOKEN_KEY=os.getenv("REFRESH_TOKEN_KEY", "sling_bag_refresh_secret_key_default")
JWT_ALG="HS256"
ACCESS_TOKEN_EXP_MIN=15
REFRESH_TOKEN_EXP_DAYS=7


def create_access_token(refresh_token:str):
    try:
        decoded_jwt=jwt.decode(
            jwt=refresh_token,
            key=REFRESH_TOKEN_KEY,
            algorithms=JWT_ALG
        )
        decoded_jwt['exp']=datetime.now(timezone.utc)+timedelta(minutes=ACCESS_TOKEN_EXP_MIN)
        return jwt.encode(
            payload=decoded_jwt,
            key=ACCESS_TOKEN_KEY,
            algorithm=JWT_ALG
        )
    
    except Exception as e:
        ic(f"Invalid Token Or something went wrong {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Invalid Token Or something went wrong {e}"
        )
 
def create_refresh_token(jwt_payload:dict):
    try:
        jwt_payload['exp']=datetime.now(timezone.utc)+timedelta(days=REFRESH_TOKEN_EXP_DAYS)
        
        return jwt.encode(
            payload=jwt_payload,
            key=REFRESH_TOKEN_KEY,
            algorithm=JWT_ALG
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"something went wrong while creating refresh token {e}"
        )

def verify_token(token:str,token_key:str,token_alg:str):
    try:
        decoded_token=jwt.decode(
            jwt=token,
            algorithms=token_alg,
            key=token_key
        )
        return decoded_token
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"soemthing went wrong while verifying token {e}"
        )