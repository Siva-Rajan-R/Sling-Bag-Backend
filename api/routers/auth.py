from fastapi import APIRouter,Depends,Request,HTTPException,Response,Query
from fastapi.responses import RedirectResponse
from database.operations.pg_operations.user import AsyncSession,UsersCrud
from configs.pg_config import get_async_db
import httpx,jwt
from api.dependencies.token_revocation import revoke
from icecream import ic
import secrets,os
from dotenv import load_dotenv
from typing import Optional,Literal
from constants.temp_data import TOKENS

load_dotenv()

router=APIRouter(
    tags=["Authentication (Debuggers DAuth)"]
)

@router.get('/auth/user')
async def get_dauth_urls(request:Request, redirect_for:Optional[Literal['user','admin']]='user'):
    """
    Step 1: Initiate DAuth login.
    Fetches sign-in & sign-up URLs from Debuggers DAuth for user or admin.
    """
    base_url = os.getenv("DEB_AUTH_BASE_URL", "https://api.dauth.debuggerstechnologies.com").rstrip('/')
    apikey = os.getenv("DEB_USER_AUTH_APIKEY", "").strip('"\'')
    
    # Check if request is coming from Admin panel
    origin = request.headers.get('origin') or request.headers.get('referer') or ''
    admin_url = os.getenv("ADMIN_FRONTEND_BASEURL", "http://localhost:5174")
    
    if redirect_for == 'admin' or (admin_url and admin_url in origin):
        apikey = os.getenv("DEB_ADMIN_AUTH_APIKEY", apikey).strip('"\'')

    async with httpx.AsyncClient(timeout=30) as client:
        try:
            res = await client.post(
                f'{base_url}/auth',
                json={'apikey': apikey}
            )
            if res.status_code == 200:
                data = res.json()
                login_url = data.get('signin_url') or data.get('login_url') or data.get('url')
                signup_url = data.get('signup_url') or login_url
                return {
                    "login_url": login_url,
                    "signin_url": login_url,
                    "signup_url": signup_url,
                    "status": "success"
                }
            
            ic(f"DAuth API Error: {res.status_code} - {res.text}")
            raise HTTPException(
                status_code=res.status_code,
                detail=f"DAuth Service Error: {res.text}"
            )
        except httpx.RequestError as e:
            ic(f"Network error contacting DAuth: {e}")
            raise HTTPException(
                status_code=502,
                detail=f"Could not reach DAuth service at {base_url}. Please try again."
            )

async def _process_dauth_callback(
    request: Request,
    redirect_for: Optional[str],
    token_id: Optional[str],
    code: Optional[str],
    session: AsyncSession
):
    auth_identifier = token_id or code
    if not auth_identifier:
        raise HTTPException(status_code=400, detail="Missing token_id or code parameter from DAuth redirect.")

    base_url = os.getenv("DEB_AUTH_BASE_URL", "https://api.dauth.debuggerstechnologies.com").rstrip('/')
    apikey = os.getenv("DEB_USER_AUTH_APIKEY", "").strip('"\'')
    client_secret = os.getenv("DEB_USER_AUTH_CLIENT_SECRET", "").strip('"\'')

    if redirect_for == 'admin':
        apikey = os.getenv("DEB_ADMIN_AUTH_APIKEY", apikey).strip('"\'')
        client_secret = os.getenv("DEB_ADMIN_AUTH_CLIENT_SECRET", client_secret).strip('"\'')

    async with httpx.AsyncClient(timeout=30) as client:
        try:
            # Send exchange request to DAuth
            res = await client.post(
                f'{base_url}/auth/authenticated-user',
                json={
                    'token_id': auth_identifier,
                    'code': auth_identifier,
                    'client_id': apikey,
                    'client_secret': client_secret
                }
            )
            ic(res.status_code, res.text)
        except httpx.RequestError as e:
            ic(f"Exchange request failed: {e}")
            raise HTTPException(status_code=502, detail="Failed to communicate with DAuth server during token exchange.")

    if res.status_code != 200:
        raise HTTPException(
            status_code=res.status_code,
            detail=f"DAuth Token Exchange Failed: {res.text}"
        )

    res_data = res.json()
    jwt_token = res_data.get('token')
    if not jwt_token:
        raise HTTPException(status_code=500, detail="No JWT token returned by DAuth.")

    # Decode payload from DAuth JWT
    try:
        decoded = jwt.decode(jwt_token, options={"verify_signature": False}, algorithms=["HS256"])
        ic(decoded)
    except Exception as e:
        ic(f"Error decoding DAuth JWT: {e}")
        raise HTTPException(status_code=500, detail="Invalid token received from DAuth.")

    user_email = decoded.get('email') or decoded.get('sub') or f"user_{secrets.token_hex(4)}@dauth.local"
    user_name = decoded.get('name') or decoded.get('user_name') or user_email.split('@')[0]
    profile_url = decoded.get('profile_picture') or decoded.get('profile_pic') or decoded.get('avatar') or f"https://ui-avatars.com/api/?name={user_name}&background=000000&color=ffffff"

    # Store / update user in database
    tokens = await UsersCrud(session=session).add_user(
        user_name=user_name,
        email=user_email,
        profile_url=profile_url
    )
    ic(tokens)

    # Determine role: Compare signed in email with ADMIN_EMAIL
    admin_email = os.getenv("ADMIN_EMAIL", "").strip('"\'').strip().lower()
    clean_user_email = user_email.strip().lower()
    is_admin = bool(clean_user_email and admin_email and clean_user_email == admin_email)
    role = 'admin' if is_admin else 'user'

    ic(clean_user_email, admin_email, is_admin, role)

    # Route navigation: Admin -> Admin Dashboard; User -> Customer Store
    user_frontend = os.getenv("USER_FRONTEND_BASEURL", "http://localhost:5173").rstrip('/')
    admin_frontend = os.getenv("ADMIN_FRONTEND_BASEURL", "http://localhost:5174").rstrip('/')

    redirect_url = admin_frontend if is_admin else user_frontend
    ic(redirect_url)

    token_code = secrets.token_urlsafe(32)
    tokens_to_send = {
        "access_token": tokens["access_token"],
        "refresh_token": tokens["refresh_token"],
        "role": role,
        "token": tokens["access_token"],
        "user_name": user_name,
        "email": user_email,
        "profile_picture": profile_url
    }

    TOKENS[token_code] = tokens_to_send

    return RedirectResponse(
        url=f"{redirect_url}?token={token_code}&name={user_name}&profile={profile_url}&email={user_email}",
        status_code=302
    )

# Support /auth/user/callback (default DAuth redirect)
@router.get('/auth/user/callback')
async def dauth_user_callback_default(
    request: Request,
    code: Optional[str] = Query(None),
    token_id: Optional[str] = Query(None),
    redirect_for: Optional[str] = Query(None),
    session: AsyncSession = Depends(get_async_db)
):
    return await _process_dauth_callback(request, redirect_for, token_id, code, session)

# Support /auth/user/callback/{redirect_for}
@router.get('/auth/user/callback/{redirect_for}')
async def dauth_user_callback_param(
    request: Request,
    redirect_for: str,
    code: Optional[str] = Query(None),
    token_id: Optional[str] = Query(None),
    session: AsyncSession = Depends(get_async_db)
):
    return await _process_dauth_callback(request, redirect_for, token_id, code, session)

# Support /auth/callback
@router.get('/auth/callback')
async def dauth_callback_alias(
    request: Request,
    code: Optional[str] = Query(None),
    token_id: Optional[str] = Query(None),
    redirect_for: Optional[str] = Query(None),
    session: AsyncSession = Depends(get_async_db)
):
    return await _process_dauth_callback(request, redirect_for, token_id, code, session)

@router.get('/auth/token/access')
def get_new_access_token(token: str = Depends(revoke)):
    return {'access_token': token}

@router.get('/auth/token/both')
def auth_token_both(request: Request, token: str):
    if TOKENS.get(token, 0):
        token_var = TOKENS.get(token)
        try:
            del TOKENS[token]
        except Exception:
            pass
        return token_var
    raise HTTPException(
        status_code=401,
        detail="Unauthorized or expired Token"
    )