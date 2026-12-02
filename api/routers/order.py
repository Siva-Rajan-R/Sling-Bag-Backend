from fastapi import APIRouter,Form,File,UploadFile,Depends,Request,Query,HTTPException
from input_formats.enums.order_enums import OrderStatusEnum
from typing import List
from database.operations.pg_operations.order import OrdersCrud,AsyncSession
from configs.pg_config import get_async_db
from api.schemas.order import OrderStatusUpdateSchema
from api.dependencies.token_verification import verify
import os
from dotenv import load_dotenv
load_dotenv()

router=APIRouter(
    tags=["Order CRUD"]
)

@router.post('/order')
async def add_order(session:AsyncSession=Depends(get_async_db),user:dict=Depends(verify)):
    return await OrdersCrud(session=session,user_id=user['id']).add_order(payment_method="COD")

import razorpay
from database.operations.pg_operations.user import UserCartCrud
from api.schemas.order import RazorpayVerifySchema

def get_razorpay_client():
    key_id = os.getenv("RAZORPAY_KEY_ID", "dummy_key_id").strip('"\'')
    key_secret = os.getenv("RAZORPAY_KEY_SECRET", "dummy_secret").strip('"\'')
    return razorpay.Client(auth=(key_id, key_secret))

@router.post('/order/razorpay/create')
async def create_razorpay_order(session:AsyncSession=Depends(get_async_db), user:dict=Depends(verify)):
    user_cart = await UserCartCrud(session=session, user_id=user['id']).fetch_user_cart()
    total_amount = sum(item.total_price for item in user_cart["user_carts"])
    
    if total_amount == 0:
        raise HTTPException(status_code=400, detail="Cart is empty")

    client = get_razorpay_client()
    # Razorpay receipt max length is 40 characters. User ID is a 36 char UUID.
    short_user_id = str(user['id']).replace('-', '')[:30]
    data = { "amount": int(total_amount * 100), "currency": "INR", "receipt": f"rcpt_{short_user_id}" }
    payment = client.order.create(data=data)
    
    return {"id": payment["id"], "currency": payment["currency"], "amount": payment["amount"]}

@router.post('/order/razorpay/verify')
async def verify_razorpay_order(payload: RazorpayVerifySchema, session:AsyncSession=Depends(get_async_db), user:dict=Depends(verify)):
    client = get_razorpay_client()
    try:
        client.utility.verify_payment_signature({
            'razorpay_order_id': payload.razorpay_order_id,
            'razorpay_payment_id': payload.razorpay_payment_id,
            'razorpay_signature': payload.razorpay_signature
        })
    except razorpay.errors.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Signature verification failed")
    
    # Signature is valid, place the order
    return await OrdersCrud(session=session, user_id=user['id']).add_order(payment_method="Razorpay")

@router.put("/order/status")
async def update_order_status(ord_sts_inp:OrderStatusUpdateSchema,session:AsyncSession=Depends(get_async_db),user:dict=Depends(verify)):
    if user['email']!=os.getenv("ADMIN_EMAIL"):
        raise HTTPException(
            status_code=401,
            detail={'msg':'Unauthorized access','logout':True}
        )
    return await OrdersCrud(session=session,user_id=user['id']).update_order_status(order_id=ord_sts_inp.order_id,order_status=ord_sts_inp.order_status)

@router.delete("/order")
async def delete_order(order_id: int = Query(...), session:AsyncSession=Depends(get_async_db),user:dict=Depends(verify)):
    if user['email']!=os.getenv("ADMIN_EMAIL"):
        raise HTTPException(
            status_code=401,
            detail={'msg':'Unauthorized access','logout':True}
        )
    return await OrdersCrud(session=session,user_id=user['id']).delete_order(order_id=order_id)

@router.get("/orders")
async def fetch_orders(all:bool=Query(False),session:AsyncSession=Depends(get_async_db),user:dict=Depends(verify)):
    if all==True and user['email']!=os.getenv("ADMIN_EMAIL"):
        raise HTTPException(
            status_code=401,
            detail={'msg':'Unauthorized access','logout':True}
        )
    return await OrdersCrud(session=session,user_id=user['id']).fetch_order(isfor_all_orders=all)