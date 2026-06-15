from sqlalchemy import select,delete,update
from database.models.pg_models.orders import Orders,OrderStatusEnum
from database.models.pg_models.users import UsersCart,Users,UsersAddress
from database.operations.pg_operations.user import UserCartCrud,HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime,timezone
from security.generate_unique_id import create_unique_id
from typing import Optional
from enum import Enum
from icecream import ic

class OrdersCrud:
    def __init__(self,session:AsyncSession,user_id:str):
        self.session=session
        self.user_id=user_id
    def serialize_row(self,row):
        d = dict(row)
        for k, v in d.items():
            if isinstance(v, Enum):   # convert any enum
                d[k] = v.value
        return d
    async def add_order(self, payment_method: str = "COD"):
        try:
            async with self.session.begin():
                user_cart=await UserCartCrud(session=self.session,user_id=self.user_id).fetch_user_cart()
                ic(user_cart)
                products=[self.serialize_row(row) for row in user_cart["user_carts"]]
                ic(products)
                if user_cart["user_carts"]!=[]:
                    order_toadd=Orders(
                        user_id=self.user_id,
                        products=products,
                        status=OrderStatusEnum.WAITING,
                        payment_method=payment_method,
                        datetime=datetime.now(timezone.utc)
                    )

                    self.session.add(order_toadd)

                    await self.session.execute(delete(UsersCart).where(UsersCart.user_id==self.user_id).returning(UsersCart.id))
                    return "User order stored successfully"
                
                raise HTTPException(
                    status_code=404,
                    detail="your cart is empty"
                )
            
        except HTTPException:
            raise

        except Exception as e:
            ic(f"something went wrong while adding user order {e}")
            raise HTTPException(
                status_code=500,
                detail=f"something went wrong while adding user order {e}"
            )
        
    # pending implementation for verify user is admin or not
    async def update_order_status(self,order_id:int,order_status:OrderStatusEnum):
        try:
            async with self.session.begin():
                order_sts_toupdate=update(Orders).where(Orders.id==order_id).values(
                    status=order_status
                ).returning(Orders.id)

                order_id=(await self.session.execute(order_sts_toupdate)).scalar_one_or_none()

                if order_id:
                    return "order status updated successfully"
                
                raise HTTPException(
                    status_code=404,
                    detail="Order id not found"
                )
            
        except HTTPException:
            raise

        except Exception as e:
            ic(f"something went wrong while updating order status {e}")
            raise HTTPException(
                status_code=500,
                detail=f"something went wrong while updating order status {e}"
            )
    
    # pending implementation for verify user is admin or not
    async def delete_order(self, order_id: int):
        try:
            async with self.session.begin():
                order_sts_toupdate=delete(Orders).where(Orders.id==order_id).returning(Orders.id)

                order_id=(await self.session.execute(order_sts_toupdate)).scalar_one_or_none()

                if order_id:
                    return "order deleted successfully"
                
                raise HTTPException(
                    status_code=404,
                    detail="Order id not found"
                )
        except HTTPException:
            raise

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"something went wrong while deleting order {e}"
            )
        
    # pending implementation for verify user is admin or not
    async def fetch_order(self,isfor_all_orders:Optional[bool]=False):
        try:
            execute_statement=select(
                Orders.id,
                Orders.products,
                Orders.status,
                Orders.payment_method,
                Orders.datetime,
                Users.name,
                Users.email,
                UsersAddress.mobile_number,
                UsersAddress.address,
            ).join(
                Users,Orders.user_id==Users.id,isouter=True
            ).join(
                UsersAddress,UsersAddress.user_id==Orders.user_id,isouter=True
            )
            
            if isfor_all_orders:
                return (await self.session.execute(execute_statement)).mappings().all()
            
            return (await self.session.execute(execute_statement.where(Orders.user_id==self.user_id))).mappings().all()
        
        except HTTPException:
            raise

        except Exception as e:
            ic(f"Something went wrong while fetching orders {e}")
            return HTTPException(
                status_code=500,
                detail=f"Something went wrong while fetching orders {e}"
            )
            
        

