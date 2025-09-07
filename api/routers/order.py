from fastapi import APIRouter,Form,File,UploadFile,Depends,Request,Query
from input_formats.enums.order_enums import OrderStatusEnum
from typing import List
from database.operations.order import OrdersCrud,AsyncSession
from database.main import get_async_db
from api.schemas.order import OrderStatusUpdateSchema
from api.dependencies.token_verification import verify

router=APIRouter(
    tags=["Order CRUD"]
)

@router.post('/order')
async def add_order(session:AsyncSession=Depends(get_async_db),user_id:str=Depends(verify)):
    return await OrdersCrud(session=session,user_id=user_id).add_order()

@router.put("/order/status")
async def update_order_status(ord_sts_inp:OrderStatusUpdateSchema,session:AsyncSession=Depends(get_async_db),user_id:str=Depends(verify)):
    return await OrdersCrud(session=session,user_id=user_id).update_order_status(order_id=ord_sts_inp.order_id,order_status=ord_sts_inp.order_status)

@router.delete("/order")
async def delete_order(session:AsyncSession=Depends(get_async_db),user_id:str=Depends(verify)):
    return await OrdersCrud(session=session,user_id=user_id).delete_order()

@router.get("/orders")
async def fetch_orders(all:bool=Query(False),session:AsyncSession=Depends(get_async_db),user_id:str=Depends(verify)):
    return await OrdersCrud(session=session,user_id=user_id).fetch_order(isfor_all_orders=all)