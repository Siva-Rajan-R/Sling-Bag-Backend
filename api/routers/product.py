from fastapi import APIRouter,Form,File,UploadFile,Depends,Request,Query
from fastapi.responses import StreamingResponse,Response
from input_formats.enums.product_enums import ProductCategoryEnum
from typing import List
from database.operations.product import ProductCrud,AsyncSession
from database.main import get_async_db
from api.schemas.product import ProductDeleteSchema
from api.dependencies.token_verification import verify
from typing import Optional

router=APIRouter(
    tags=["Product CRUD"]
)


@router.post("/product")
async def add_product(
    request:Request,
    title:str=Form(...),
    description:str=Form(...),
    price:float=Form(...),
    category:ProductCategoryEnum=Form(...),
    images:List[UploadFile]=File(...),
    is_latest:bool=Form(False),
    session:AsyncSession=Depends(get_async_db)
):
    # need to be change bgt
    return await ProductCrud(
        session=session,
        user_id=""
    ).add_product(
        title=title,
        description=description,
        price=price,
        category=category,
        images=images,
        is_latest=is_latest,
        baseurl=request.base_url.__str__()

    )

@router.delete("/product")
async def delete_product(del_inp:ProductDeleteSchema,session:AsyncSession=Depends(get_async_db)):
    return await ProductCrud(session=session,user_id='').delete_product(product_id=del_inp.product_id)

@router.get('/products')
async def fetch_product(latest:Optional[bool]=Query(False),session:AsyncSession=Depends(get_async_db),user_id:str=Depends(verify)):
    return await ProductCrud(session=session,user_id=user_id).fetch_product(latest)

@router.get('/{product_id}/{image_id}')
async def fetch_product_image(product_id:str,image_id:str,session:AsyncSession=Depends(get_async_db)):
    image =await ProductCrud(session=session,user_id='').fetch_product_image(product_id=product_id,image_id=image_id)
    return Response(content=image,media_type="image/jpeg")
