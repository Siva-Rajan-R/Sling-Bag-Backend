from database.models.pg_models.users import UsersAddress,UsersCart,Users
from database.models.pg_models.products import Products
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import update,delete,select,and_
from sqlalchemy import func
from datetime import datetime,timedelta,timezone
from fastapi.exceptions import HTTPException
from input_formats.dicts.product_dict import ProductDict
from pydantic import EmailStr
from security.generate_unique_id import create_unique_id
from security.generate_token import create_access_token,create_refresh_token
from icecream import ic
from typing import Optional


class UserAddressCrud:
    def __init__(self,session:AsyncSession,user_id:str):
        self.session=session
        self.user_id=user_id

    # pending implementation for user verification

    async def add_update(self,user_address:str,user_mobile_number:str):
        try:
            async with self.session.begin():
                user_addr_to_update=update(UsersAddress).where(UsersAddress.user_id==self.user_id).values(
                    user_id=self.user_id,
                    address=user_address,
                    mobile_number=user_mobile_number,
                    datetime=datetime.now(timezone.utc)
                ).returning(UsersAddress.id)

                user_addr_id=(await self.session.execute(user_addr_to_update)).scalar_one_or_none()

                if not user_addr_id:
                    user_addr_to_add=UsersAddress(
                        user_id=self.user_id,
                        address=user_address,
                        mobile_number=user_mobile_number,
                        datetime=datetime.now(timezone.utc)
                    )

                    self.session.add(user_addr_to_add)
                
                return "user address added or updated successfully"
        
        except HTTPException:
            raise

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"something went wrong while adding or updating user address {e}"
            )
    
    # pending implementation for user verification
    async def fetch_address(self):
        try:
            user_adddress=(await self.session.execute(
                select(
                    UsersAddress.id,
                    UsersAddress.address,
                    UsersAddress.mobile_number
                ).where(
                    UsersAddress.user_id==self.user_id
                )
            )).mappings().all()
            ic(user_adddress)
            if user_adddress==[]:
                return {
                'street':'' ,
                'city':'',
                'state':'',
                'zipcode':'',
                'country':'',
                'mobile_number':''
            }
            data=user_adddress[0]['address'].split(',')
            ic(data)
            return {
                'street':data[0] ,
                'city':data[1],
                'state':data[2],
                'zipcode':data[3],
                'country':data[4],
                'mobile_number':user_adddress[0]['mobile_number']
            }
        
        except HTTPException:
            raise

        except Exception as e:
            ic(f"something went wrong while fetching user address {e}")
            raise HTTPException(
                status_code=500,
                detail=f"something went wrong while fetching user address {e}"
            )
        
class UserCartCrud:
    def __init__(self,session:AsyncSession,user_id:str):
        self.session=session
        self.user_id=user_id

    # pending implementation for user verification
    async def add_update(self, product_id: str, quantity: int, custom_instruction: Optional[str] = None):
        try:
            async with self.session.begin():
                product = (await self.session.execute(
                    select(Products.price, Products.offer_price).where(Products.id == product_id)
                )).mappings().first()
                ic(product)
                if not product:
                    raise HTTPException(
                        status_code=404,
                        detail='product id not found'
                    )
                
                # Effective unit price calculation
                unit_price = product['offer_price'] if (product['offer_price'] and product['offer_price'] > 0) else product['price']

                if quantity <= 0:
                    await self.session.execute(delete(UsersCart).where(and_(UsersCart.product_id == product_id, UsersCart.user_id == self.user_id)))
                    return 'User Cart added or updated successfully'

                update_vals = {
                    "quantity": quantity,
                    "total_price": quantity * unit_price
                }
                if custom_instruction is not None:
                    update_vals["custom_instruction"] = custom_instruction

                cart_to_update = update(UsersCart).where(and_(UsersCart.product_id == product_id, UsersCart.user_id == self.user_id)).values(
                    **update_vals
                ).returning(UsersCart.id)

                cart_id = (await self.session.execute(cart_to_update)).scalar_one_or_none()
                ic(cart_id)
                if not cart_id:
                    self.session.add(
                        UsersCart(
                            user_id=self.user_id,
                            product_id=product_id,
                            quantity=quantity,
                            total_price=quantity * unit_price,
                            custom_instruction=custom_instruction,
                            datetime=datetime.now(timezone.utc)
                        )
                    )

                return "user cart added or updated successfully"
        
        except HTTPException:
            raise

        except Exception as e:
            ic(f"something went wrong while adding a user cart {e}")
            raise HTTPException(
                status_code=500,
                detail=f"something went wrong while adding a user cart {e}"
            )
        
    async def delete(self,product_id:str):
        try:
            async with self.session.begin():
                cart_product_todel=delete(UsersCart).where(and_(UsersCart.product_id==product_id,UsersCart.user_id==self.user_id)).returning(UsersCart.id)
                cart_id=(await self.session.execute(cart_product_todel)).scalar_one_or_none()
                if not cart_id:
                    raise HTTPException(
                        status_code=404,
                        detail='invalid product or user'
                    )
                
                return "user cart product deleted successfully"
        
        except HTTPException:
            raise

        except Exception as e:
            ic(f"something went wrong while deleting a user cart {e}")
            raise HTTPException(
                status_code=500,
                detail=f"something went wrong while deleting a user cart {e}"
            )
    
    async def fetch_user_cart(self):
        try:
            user_carts = await self.session.execute(
                select(
                    UsersCart.product_id,
                    UsersCart.quantity,
                    UsersCart.total_price,
                    UsersCart.custom_instruction,
                    Products.category,
                    Products.title,
                    Products.description,
                    Products.price,
                    Products.offer_price,
                    Products.label,
                    Products.is_customizable,
                    Products.image_urls
                )
                .join(Products, Products.id == UsersCart.product_id, full=True, isouter=True)
                .where(UsersCart.user_id == self.user_id)
            )

            return {'user_carts': user_carts.mappings().all()}
        
        except HTTPException:
            raise

        except Exception as e:
            ic(f"something went wrong while fetching user cart {e}")
            raise HTTPException(
                status_code=500,
                detail=f"something went wrong while fetching user cart {e}"
            )
        
    async def fetch_user_cart_count(self):
        try:
            cart_count=await self.session.execute(
                select(func.coalesce(func.sum(UsersCart.quantity),0)).where(UsersCart.user_id==self.user_id)
            )

            return {'cart_count':cart_count.scalar_one()}
        
        except HTTPException:
            raise

        except Exception as e:
            ic(f"something went wrong while fetching user cart count {e}")
            raise HTTPException(
                status_code=500,
                detail=f"something went wrong while fetching user cart count {e}"
            )
        

class UsersCrud:
    def __init__(self,session:AsyncSession):
        self.session=session

    async def add_user(self,user_name:str,email:EmailStr,profile_url:str):
        try:
            async with self.session.begin():
                user_id=(await self.session.execute(select(Users.id).where(Users.email==email))).scalar_one_or_none()
                ic(user_id)
                if not user_id:
                    user_id=create_unique_id(user_name)

                    user_to_add=Users(
                        id=user_id,
                        name=user_name,
                        email=email,
                        profile_pic_url=profile_url,
                        datetime=datetime.now(timezone.utc)
                    )

                    self.session.add(user_to_add)

                refresh_token=create_refresh_token({'user_id':user_id})
                access_token=create_access_token(refresh_token=refresh_token)

                return {
                    'access_token':access_token,
                    'refresh_token':refresh_token
                }
        
        except HTTPException:
            raise

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"something went wrong while adding user {e}"
            )
