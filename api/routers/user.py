from fastapi import APIRouter,Form,File,UploadFile,Depends,Request,Query,HTTPException,Response
from fastapi.responses import RedirectResponse
from typing import List
from database.operations.user import UserAddressCrud,UserCartCrud,AsyncSession,UsersCrud
from database.main import get_async_db
from api.schemas.user import UserAddressSchema,UserCartSchema
import httpx,jwt
from api.dependencies.token_verification import verify
from api.dependencies.token_revocation import revoke
from icecream import ic
from security.generate_token import create_access_token,create_refresh_token
import secrets,os
from dotenv import load_dotenv
load_dotenv()

router=APIRouter(
    tags=["UserAddress and UserCart CRUD"]
)


TOKENS={}
# for user address
@router.post("/user/address")
async def add_address(user_addr_inp:UserAddressSchema,session:AsyncSession=Depends(get_async_db),user_id:str=Depends(verify)):
    return await UserAddressCrud(session=session,user_id=user_id).add_update(user_address=user_addr_inp.address,user_mobile_number=user_addr_inp.mobile_number)

@router.get("/user/address")
async def fetch_address(session:AsyncSession=Depends(get_async_db),user_id:str=Depends(verify)):
    return await UserAddressCrud(session=session,user_id=user_id).fetch_address()


# for user cart
@router.post("/user/cart")
async def add_user_cart(prod_inp:UserCartSchema,session:AsyncSession=Depends(get_async_db),user_id:str=Depends(verify)):
    return await UserCartCrud(session=session,user_id=user_id).add_update(product_id=prod_inp.product_id,quantity=prod_inp.quantity)

@router.get("/user/cart")
async def fetch_cart(session:AsyncSession=Depends(get_async_db),user_id:str=Depends(verify)):
    return await UserCartCrud(session=session,user_id=user_id).fetch_user_cart()

@router.get("/user/cart/count")
async def fetch_cart(session:AsyncSession=Depends(get_async_db),user_id:str=Depends(verify)):
    return await UserCartCrud(session=session,user_id=user_id).fetch_user_cart_count()

@router.get('/auth/user')
async def userLogin(request:Request):
    async with httpx.AsyncClient() as req:
        res=await req.post(f'{os.getenv("DEB_AUTH_BASE_URL")}/auth',json={'apikey':os.getenv("DEB_AUTH_APIKEY")})
    if res.status_code==200:
        print(res.json())
        return res.json()
    raise HTTPException(
        status_code=res.status_code,
        detail=res.text
    )

@router.get('/auth/user/callback')
async def userCallBack(code:str,response:Response,session:AsyncSession=Depends(get_async_db)):
    async with httpx.AsyncClient() as req:
        res=await req.post(f'{os.getenv("DEB_AUTH_BASE_URL")}/auth/authenticated-user',json={'code':code,'client_secret':os.getenv("DEB_AUTH_CLIENT_SECRET")})
        print(res)
    if res.status_code==200:
        decoded=jwt.decode(res.json()['token'],options={"verify_signature": False},algorithms="HS256")
        ic(decoded)
        tokens=await UsersCrud(session=session).add_user(user_name=decoded['name'],email=decoded['email'],profile_url=decoded['profile_picture'])
        ic(tokens)
        token_code=secrets.token_urlsafe(32)
        TOKENS[token_code]={"access_token":tokens["access_token"],"refresh_token":tokens["refresh_token"]}
        redirect_response=RedirectResponse(url=f"http://localhost:5173?token={token_code}&name={decoded['name']}&profile={decoded['profile_picture']}",status_code=302,headers={})
        return redirect_response
    raise HTTPException(
        status_code=res.status_code,
        detail=res.text 
    )

@router.get('/auth/token/access')
def get_new_access_token(token:str=Depends(revoke)):
    return {'access_token':token}

@router.get('/auth/token/both')
def auth_token_both(request:Request,token:str):
    ic(token,type(token))
    ic(request.cookies.get('access_token'),request.cookies.get('refresh_token'))
    if TOKENS.get(token,0):
        ic(TOKENS.get(token))
        token_var=TOKENS.get(token)
        # del TOKENS[token]

        return {"access_token":token_var["access_token"],'refresh_token':token_var["refresh_token"]}
    raise HTTPException(
        status_code=401,
        detail="Unauthorized Token"
    )
