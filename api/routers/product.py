from fastapi import APIRouter, Form, File, UploadFile, Depends, Request, Query, HTTPException
from fastapi.responses import Response
from typing import List, Optional
from database.operations.pg_operations.product import ProductCrud, AsyncSession
from configs.pg_config import get_async_db
from api.dependencies.token_verification import verify
import os
from dotenv import load_dotenv

load_dotenv()

router = APIRouter(tags=["Product CRUD"])

@router.post("/product")
async def add_product(
    request: Request,
    title: str = Form(...),
    description: str = Form(...),
    price: float = Form(...),
    category: str = Form(...),
    images: List[UploadFile] = File(...),
    is_latest: bool = Form(False),
    offer_price: Optional[int] = Form(None),
    label: Optional[str] = Form(None),
    is_customizable: bool = Form(False),
    session: AsyncSession = Depends(get_async_db),
    user: dict = Depends(verify)
):
    if user['email'] != os.getenv("ADMIN_EMAIL"):
        raise HTTPException(
            status_code=401,
            detail={'msg': 'Unauthorized access', 'logout': True}
        )
    return await ProductCrud(
        session=session,
        user_id=user['id']
    ).add_product(
        title=title,
        description=description,
        price=int(price),
        category=category,
        images=images,
        is_latest=is_latest,
        offer_price=int(offer_price) if offer_price is not None and offer_price != '' else None,
        label=label.strip() if label and label.strip() != '' else None,
        is_customizable=is_customizable,
        baseurl=str(request.base_url)
    )

@router.put("/product")
async def update_product(
    product_id: str = Form(...),
    title: str = Form(...),
    description: str = Form(...),
    price: float = Form(...),
    category: str = Form(...),
    is_latest: bool = Form(False),
    offer_price: Optional[int] = Form(None),
    label: Optional[str] = Form(None),
    is_customizable: bool = Form(False),
    session: AsyncSession = Depends(get_async_db),
    user: dict = Depends(verify)
):
    if user['email'] != os.getenv("ADMIN_EMAIL"):
        raise HTTPException(
            status_code=401,
            detail={'msg': 'Unauthorized access', 'logout': True}
        )
    return await ProductCrud(
        session=session,
        user_id=user['id']
    ).update_product(
        product_id=product_id,
        title=title,
        description=description,
        price=int(price),
        category=category,
        is_latest=is_latest,
        offer_price=int(offer_price) if offer_price is not None and offer_price != '' else None,
        label=label.strip() if label and label.strip() != '' else None,
        is_customizable=is_customizable
    )

@router.delete("/product")
async def delete_product(
    product_id: str = Query(...),
    session: AsyncSession = Depends(get_async_db),
    user: dict = Depends(verify)
):
    if user['email'] != os.getenv("ADMIN_EMAIL"):
        raise HTTPException(
            status_code=401,
            detail={'msg': 'Unauthorized access', 'logout': True}
        )
    return await ProductCrud(session=session, user_id=user['id']).delete_product(product_id=product_id)

@router.get('/products')
async def fetch_product(
    request: Request,
    latest: Optional[bool] = Query(False),
    session: AsyncSession = Depends(get_async_db)
):
    return await ProductCrud(session=session, user_id='').fetch_products(latest)

@router.get('/products/{product_id}')
async def get_product_info(
    request: Request,
    product_id: str,
    cart_info: Optional[bool] = Query(False),
    session: AsyncSession = Depends(get_async_db)
):
    user_id = ''
    if cart_info:
        user_id = (await verify(request=request, session=session))['id']

    product = await ProductCrud(session=session, user_id=user_id).fetch_product_info(product_id)
    if not product['product']:
        raise HTTPException(
            status_code=404,
            detail="Product Not Found"
        )
    return product

@router.get('/{product_id}/{image_id}')
async def fetch_product_image(
    product_id: str,
    image_id: str,
    session: AsyncSession = Depends(get_async_db)
):
    image = await ProductCrud(session=session, user_id='').fetch_product_image(product_id=product_id, image_id=image_id)
    return Response(content=image, media_type="image/jpeg")

from database.operations.pg_operations.reviews import ReviewCrud
from pydantic import BaseModel

class ReviewCreateSchema(BaseModel):
    user_name: str
    user_email: Optional[str] = None
    rating: int
    comment: str

@router.get('/product/{product_id}/reviews')
async def get_product_reviews(product_id: str, session: AsyncSession = Depends(get_async_db)):
    return await ReviewCrud(session=session).get_reviews(product_id)

@router.post('/product/{product_id}/review')
async def add_product_review(
    product_id: str,
    payload: ReviewCreateSchema,
    session: AsyncSession = Depends(get_async_db)
):
    return await ReviewCrud(session=session).add_review(
        product_id=product_id,
        user_name=payload.user_name,
        user_email=payload.user_email,
        rating=payload.rating,
        comment=payload.comment
    )
