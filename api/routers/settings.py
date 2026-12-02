from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from configs.pg_config import get_async_db
from sqlalchemy.ext.asyncio import AsyncSession
from database.operations.pg_operations.settings import SettingsCrud, CategoryCrud
from api.dependencies.token_verification import verify
import os
from dotenv import load_dotenv

load_dotenv()

router = APIRouter(tags=["Store Settings & Categories"])

class SettingsUpdateSchema(BaseModel):
    delivery_charge: int
    free_delivery_above: int
    return_policy: str
    refund_policy: str

class CategoryAddSchema(BaseModel):
    name: str

@router.get("/settings")
async def get_store_settings(session: AsyncSession = Depends(get_async_db)):
    return await SettingsCrud(session=session).get_settings()

@router.put("/settings")
async def update_store_settings(
    payload: SettingsUpdateSchema,
    session: AsyncSession = Depends(get_async_db),
    user: dict = Depends(verify)
):
    if user['email'] != os.getenv("ADMIN_EMAIL"):
        raise HTTPException(status_code=401, detail={'msg': 'Unauthorized access', 'logout': True})
    return await SettingsCrud(session=session).update_settings(
        delivery_charge=payload.delivery_charge,
        free_delivery_above=payload.free_delivery_above,
        return_policy=payload.return_policy,
        refund_policy=payload.refund_policy
    )

@router.get("/categories")
async def get_categories(session: AsyncSession = Depends(get_async_db)):
    return await CategoryCrud(session=session).get_categories()

@router.post("/category")
async def add_category(
    payload: CategoryAddSchema,
    session: AsyncSession = Depends(get_async_db),
    user: dict = Depends(verify)
):
    if user['email'] != os.getenv("ADMIN_EMAIL"):
        raise HTTPException(status_code=401, detail={'msg': 'Unauthorized access', 'logout': True})
    return await CategoryCrud(session=session).add_category(name=payload.name)
