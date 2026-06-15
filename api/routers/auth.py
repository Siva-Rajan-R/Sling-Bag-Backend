from fastapi import APIRouter,Form,Depends,Request,HTTPException,Response
from fastapi.responses import RedirectResponse
from database.operations.pg_operations.user import AsyncSession,UsersCrud
from configs.pg_config import get_async_db
import httpx,jwt
from api.dependencies.token_revocation import revoke
from icecream import ic
import secrets,os,random
from dotenv import load_dotenv
from typing import Optional,Literal
from constants.temp_data import TOKENS
from pydantic import BaseModel, EmailStr
from utils.mailer import send_otp_email

load_dotenv()

router=APIRouter(
    tags=["Authentication"]
)

TEMP_OTPS = {} # Format: { "email@example.com": "123456" }

class OTPSendRequest(BaseModel):
    email: EmailStr

class OTPVerifyRequest(BaseModel):
    email: EmailStr
    otp: str


@router.post('/auth/otp/send')
async def send_otp(request_data: OTPSendRequest):
    email = request_data.email
    # Generate 6 digit OTP
    otp = str(random.randint(100000, 999999))
    TEMP_OTPS[email] = otp
    
    # Send email
    success = send_otp_email(email, otp)
    if success:
        return {"message": "OTP sent successfully"}
    else:
        raise HTTPException(status_code=500, detail="Failed to send OTP email")

@router.post('/auth/otp/verify')
async def verify_otp(request_data: OTPVerifyRequest, session: AsyncSession = Depends(get_async_db)):
    email = request_data.email
    otp = request_data.otp

    if email not in TEMP_OTPS or TEMP_OTPS[email] != otp:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")

    # OTP is valid, remove it
    del TEMP_OTPS[email]

    # Deriving a simple username and default profile pic
    user_name = email.split("@")[0]
    profile_url = "https://ui-avatars.com/api/?name=" + user_name

    # Create or fetch user in DB
    tokens = await UsersCrud(session=session).add_user(user_name=user_name, email=email, profile_url=profile_url)
    
    role = 'user'
    if email == os.getenv("ADMIN_EMAIL"):
        role = 'admin'

    return {
        "access_token": tokens["access_token"],
        "refresh_token": tokens["refresh_token"],
        "user_name": user_name,
        "profile_picture": profile_url,
        "role": role
    }


@router.post('/auth/admin/otp/verify')
async def verify_admin_otp(request_data: OTPVerifyRequest, session: AsyncSession = Depends(get_async_db)):
    email = request_data.email
    otp = request_data.otp

    if email != os.getenv("ADMIN_EMAIL"):
        raise HTTPException(status_code=403, detail="Unauthorized: Admin access required.")

    if email not in TEMP_OTPS or TEMP_OTPS[email] != otp:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")

    # OTP is valid, remove it
    del TEMP_OTPS[email]

    user_name = email.split("@")[0]
    profile_url = "https://ui-avatars.com/api/?name=" + user_name

    # Create or fetch user in DB
    tokens = await UsersCrud(session=session).add_user(user_name=user_name, email=email, profile_url=profile_url)
    
    return {
        "access_token": tokens["access_token"],
        "refresh_token": tokens["refresh_token"],
        "user_name": user_name,
        "profile_picture": profile_url,
        "role": 'admin'
    }

@router.get('/auth/user')
async def userLogin(request:Request):
    async with httpx.AsyncClient(timeout=60) as req:
        apikey=os.getenv("DEB_USER_AUTH_APIKEY")
        ic(request.headers.get('origin'))
        if request.headers.get('origin')==os.getenv("ADMIN_FRONTEND_BASEURL"):
            apikey=os.getenv('DEB_ADMIN_AUTH_APIKEY')
        res=await req.post(f'{os.getenv("DEB_AUTH_BASE_URL")}/auth',json={'apikey':apikey})
    if res.status_code==200:
        print(res.json())
        return res.json()
    raise HTTPException(
        status_code=res.status_code,
        detail=res.text
    )

@router.get('/auth/user/callback/{redirect_for}')
async def userCallBack(code:str,response:Response,request:Request,redirect_for:Optional[Literal['user','admin']]='user',session:AsyncSession=Depends(get_async_db)):
    async with httpx.AsyncClient() as req:
        client_secret=os.getenv("DEB_USER_AUTH_CLIENT_SECRET")
        if redirect_for=='admin':
            client_secret=os.getenv("DEB_ADMIN_AUTH_CLIENT_SECRET")
        res=await req.post(f'{os.getenv("DEB_AUTH_BASE_URL")}/auth/authenticated-user',json={'code':code,'client_secret':client_secret})
        print(res)
    if res.status_code==200:
        decoded=jwt.decode(res.json()['token'],options={"verify_signature": False},algorithms="HS256")
        ic(decoded)
        tokens=await UsersCrud(session=session).add_user(user_name=decoded['name'],email=decoded['email'],profile_url=decoded['profile_picture'])
        ic(tokens)
        token_code=secrets.token_urlsafe(32)
        role='user'
        if decoded['email']==os.getenv("ADMIN_EMAIL"):
            role='admin'
        redirect_url=os.getenv("USER_FRONTEND_BASEURL")
        tokens_to_send={"access_token":tokens["access_token"],"refresh_token":tokens["refresh_token"],'role':role}
        if role=='admin' and redirect_for=='admin':
            redirect_url=os.getenv("ADMIN_FRONTEND_BASEURL")
            tokens_to_send={'token':tokens["access_token"],'role':role}

        TOKENS[token_code]=tokens_to_send

        redirect_response=RedirectResponse(url=f"{redirect_url}?token={token_code}&name={decoded['name']}&profile={decoded['profile_picture']}",status_code=302,headers={})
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
        return token_var
    raise HTTPException(
        status_code=401,
        detail="Unauthorized Token"
    )