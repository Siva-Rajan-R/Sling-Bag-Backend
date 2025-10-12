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
    return await OrdersCrud(session=session,user_id=user['id']).add_order()

@router.put("/order/status")
async def update_order_status(ord_sts_inp:OrderStatusUpdateSchema,session:AsyncSession=Depends(get_async_db),user:dict=Depends(verify)):
    if user['email']!=os.getenv("ADMIN_EMAIL"):
        raise HTTPException(
            status_code=401,
            detail={'msg':'Unauthorized access','logout':True}
        )
    return await OrdersCrud(session=session,user_id=user['id']).update_order_status(order_id=ord_sts_inp.order_id,order_status=ord_sts_inp.order_status)

@router.delete("/order")
async def delete_order(session:AsyncSession=Depends(get_async_db),user:dict=Depends(verify)):
    if user['email']!=os.getenv("ADMIN_EMAIL"):
        raise HTTPException(
            status_code=401,
            detail={'msg':'Unauthorized access','logout':True}
        )
    return await OrdersCrud(session=session,user_id=user['id']).delete_order()

@router.get("/orders")
async def fetch_orders(all:bool=Query(False),session:AsyncSession=Depends(get_async_db),user:dict=Depends(verify)):
    if all==True and user['email']!=os.getenv("ADMIN_EMAIL"):
        raise HTTPException(
            status_code=401,
            detail={'msg':'Unauthorized access','logout':True}
        )
    return await OrdersCrud(session=session,user_id=user['id']).fetch_order(isfor_all_orders=all)