from fastapi import APIRouter,Depends,Query
from database.operations.pg_operations.user import UserAddressCrud,UserCartCrud,AsyncSession
from configs.pg_config import get_async_db
from api.schemas.user import UserAddressSchema,UserCartSchema
from api.dependencies.token_verification import verify
from icecream import ic
from dotenv import load_dotenv
load_dotenv()

router=APIRouter(
    tags=["UserAddress and UserCart CRUD"]
)

# for user address
@router.post("/user/address")
async def add_address(user_addr_inp:UserAddressSchema,session:AsyncSession=Depends(get_async_db),user:dict=Depends(verify)):
    return await UserAddressCrud(session=session,user_id=user['id']).add_update(user_address=user_addr_inp.address,user_mobile_number=user_addr_inp.mobile_number)

@router.get("/user/address")
async def fetch_address(session:AsyncSession=Depends(get_async_db),user:dict=Depends(verify)):
    return await UserAddressCrud(session=session,user_id=user['id']).fetch_address()

# for user cart
@router.post("/user/cart")
async def add_user_cart(prod_inp:UserCartSchema,session:AsyncSession=Depends(get_async_db),user:dict=Depends(verify)):
    return await UserCartCrud(session=session,user_id=user['id']).add_update(product_id=prod_inp.product_id,quantity=prod_inp.quantity,custom_instruction=prod_inp.custom_instruction)

@router.delete('/user/cart')
async def delete_user_cart(product_id:str=Query(None),session:AsyncSession=Depends(get_async_db),user:dict=Depends(verify)):
    return await UserCartCrud(session=session,user_id=user['id']).delete(product_id=product_id)

@router.get("/user/cart")
async def fetch_cart(session:AsyncSession=Depends(get_async_db),user:dict=Depends(verify)):
    return await UserCartCrud(session=session,user_id=user['id']).fetch_user_cart()

@router.get("/user/cart/count")
async def fetch_cart(session:AsyncSession=Depends(get_async_db),user:dict=Depends(verify)):
    return await UserCartCrud(session=session,user_id=user['id']).fetch_user_cart_count()
