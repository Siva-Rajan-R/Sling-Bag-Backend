from security.generate_token import create_access_token,ACCESS_TOKEN_KEY,REFRESH_TOKEN_KEY,JWT_ALG
from fastapi.requests import Request
from fastapi.exceptions import HTTPException
from icecream import ic

def revoke(request:Request):
    try:
        bearer_token=request.headers.get("authorization")
        if 'Bearer' not in bearer_token:
            raise HTTPException(
                status_code=422,
                detail="Invalid token type"
            )
        bearer,token = bearer_token.split(' ')
        ic(bearer,token)
        access_token=create_access_token(refresh_token=token)
        if access_token:
            return access_token
    
    except HTTPException:
        raise

    except Exception as e:
        ic(f"something went wrong while verifying token {e}")
        raise HTTPException(
            status_code=500,
            detail=f"something went wrong while verifying token {e}"
        )