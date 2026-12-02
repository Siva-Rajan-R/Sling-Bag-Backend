from sqlalchemy import select, delete, update, func, or_
from database.models.pg_models.products import Products, ProductsImages, ProductCategories
from database.models.pg_models.users import UsersCart
from database.operations.pg_operations.user import UserCartCrud, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone
from security.generate_unique_id import create_unique_id
from typing import Optional, List
from fastapi import UploadFile
from icecream import ic

class __ProductCrudInputs:
    def __init__(self, session: AsyncSession, user_id: str):
        self.session = session
        self.user_id = user_id

class ProductCrud(__ProductCrudInputs):
    async def add_product(
        self,
        title: str,
        description: str,
        price: int,
        category: str,
        images: List[UploadFile],
        baseurl: str,
        is_latest: bool = False,
        offer_price: Optional[int] = None,
        label: Optional[str] = None,
        is_customizable: bool = False
    ):
        try:
            async with self.session.begin():
                product_id = create_unique_id(title)
                utc = datetime.now(timezone.utc)
                product_image_urls = []
                products_toadd = []

                for image in images:
                    cur_imgid = create_unique_id(title)
                    products_toadd.append(
                        ProductsImages(
                            id=cur_imgid,
                            product_id=product_id,
                            image=image.file.read(),
                            datetime=utc
                        )
                    )
                    image_url = baseurl + f"{product_id}/" + cur_imgid
                    product_image_urls.append(image_url)

                products_toadd.append(
                    Products(
                        id=product_id,
                        title=title,
                        description=description,
                        price=price,
                        offer_price=offer_price,
                        label=label,
                        is_customizable=is_customizable,
                        category=category.lower().strip(),
                        image_urls=product_image_urls,
                        datetime=utc,
                        is_latest=is_latest
                    )
                )

                self.session.add_all(products_toadd)

                # Ensure category exists in ProductCategories
                clean_cat = category.lower().strip()
                cat_exists = (await self.session.execute(
                    select(ProductCategories.id).where(ProductCategories.name == clean_cat)
                )).scalar_one_or_none()
                if not cat_exists:
                    self.session.add(ProductCategories(name=clean_cat))

                return "product added successfully"

        except HTTPException:
            raise
        except Exception as e:
            ic(f"something went wrong while adding product {e}")
            raise HTTPException(
                status_code=500,
                detail=f"something went wrong while adding product {e}"
            )

    async def update_product(
        self,
        product_id: str,
        title: str,
        description: str,
        price: int,
        category: str,
        is_latest: bool,
        offer_price: Optional[int] = None,
        label: Optional[str] = None,
        is_customizable: bool = False
    ):
        try:
            async with self.session.begin():
                clean_cat = category.lower().strip()
                product_toupdate = update(Products).where(Products.id == product_id).values(
                    title=title,
                    description=description,
                    price=price,
                    offer_price=offer_price,
                    label=label,
                    is_customizable=is_customizable,
                    category=clean_cat,
                    is_latest=is_latest
                ).returning(Products.id)

                updated_id = (await self.session.execute(product_toupdate)).scalar_one_or_none()
                if updated_id:
                    # Ensure category exists
                    cat_exists = (await self.session.execute(
                        select(ProductCategories.id).where(ProductCategories.name == clean_cat)
                    )).scalar_one_or_none()
                    if not cat_exists:
                        self.session.add(ProductCategories(name=clean_cat))

                    return "Product updated successfully"

                raise HTTPException(status_code=404, detail="Product id not found")
        except HTTPException:
            raise
        except Exception as e:
            ic(f"something went wrong while updating product {e}")
            raise HTTPException(status_code=500, detail=f"something went wrong while updating product {e}")

    async def delete_product(self, product_id):
        try:
            async with self.session.begin():
                product_todel = delete(Products).where(Products.id == product_id).returning(Products.id)
                pid = (await self.session.execute(product_todel)).scalar_one_or_none()
                if pid:
                    return "Product deleted successfully"
                raise HTTPException(
                    status_code=404,
                    detail="Product id not found"
                )
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"something went wrong while deleting product {e}"
            )

    async def fetch_products(self, latest: Optional[bool] = False):
        try:
            condition = (or_(Products.is_latest == True, Products.is_latest == False))
            if latest:
                condition = (Products.is_latest == True)

            products = await self.session.execute(
                select(
                    Products.id,
                    Products.title,
                    Products.description,
                    Products.price,
                    Products.offer_price,
                    Products.label,
                    Products.is_customizable,
                    Products.category,
                    Products.image_urls,
                    Products.is_latest,
                ).where(condition)
            )

            return {'products': products.mappings().all()}
        except HTTPException:
            raise
        except Exception as e:
            ic(f"something went wrong while fetching products {e}")
            raise HTTPException(
                status_code=500,
                detail=f"something went wrong while fetching products {e}"
            )

    async def fetch_product_info(self, product_id):
        try:
            products = await self.session.execute(
                select(
                    Products.id,
                    Products.title,
                    Products.description,
                    Products.price,
                    Products.offer_price,
                    Products.label,
                    Products.is_customizable,
                    Products.category,
                    Products.image_urls,
                    Products.is_latest,
                    func.coalesce(UsersCart.quantity, 0).label('cart_quantity'),
                ).join(
                    UsersCart,
                    (UsersCart.product_id == Products.id) & (UsersCart.user_id == self.user_id),
                    isouter=True
                ).where(
                    product_id == Products.id
                )
            )

            return {'product': products.mappings().first()}
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"something went wrong while fetching products {e}"
            )

    async def fetch_product_image(self, product_id: str, image_id: str):
        try:
            image = await self.session.execute(
                select(ProductsImages.image).where(
                    ProductsImages.product_id == product_id,
                    ProductsImages.id == image_id
                )
            )

            img_bytes = image.scalar_one_or_none()
            if img_bytes:
                return img_bytes

            raise HTTPException(
                status_code=404,
                detail="Product image not found"
            )
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"something went wrong while fetching product image {e}"
            )