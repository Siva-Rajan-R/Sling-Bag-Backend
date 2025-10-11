from security.generate_token import verify_token,ACCESS_TOKEN_KEY,REFRESH_TOKEN_KEY,JWT_ALG
from fastapi.requests import Request
from fastapi.exceptions import HTTPException
from fastapi import Depends
from icecream import ic
from configs.pg_config import get_async_db,AsyncSession
from sqlalchemy import select
from database.models.pg_models.users import Users

async def verify(request:Request,session:AsyncSession=Depends(get_async_db)):
    try:
        bearer_token=request.headers.get("Authorization")
        if not bearer_token:
            raise HTTPException(
                status_code=401,
                detail={'msg':"Authorization header missing",'logout':True}
            )
        
        ic(bearer_token)
        ic('here')
        if not bearer_token and 'Bearer' not in bearer_token:
            raise HTTPException(
                status_code=422,
                detail="Invalid token type"
            )
        bearer,token = bearer_token.split(' ')
        ic(bearer,token)
        verified_token=verify_token(token=token,token_key=ACCESS_TOKEN_KEY,token_alg=JWT_ALG)
        if verified_token:
            user_id=verified_token['user_id']
            verified_user=(await session.execute(select(Users.id,Users.email).where(Users.id==user_id))).mappings().first()
            if not verified_user:
                raise HTTPException(
                    status_code=404,
                    detail="user not found"
                )
            await session.close()
            ic(verified_user)
            return verified_user
    
    except HTTPException:
        raise

    except Exception as e:
        ic(f"something went wrong while verifying token {e}")
        raise HTTPException(
            status_code=500,
            detail=f"something went wrong while verifying token {e}"
        )