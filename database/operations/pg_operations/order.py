from sqlalchemy import select, delete, update
from database.models.pg_models.orders import Orders, OrderStatusEnum
from database.models.pg_models.users import UsersCart, Users, UsersAddress
from database.operations.pg_operations.user import UserCartCrud, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone
from enum import Enum
from icecream import ic
from utils.mailer import send_order_confirmation_email, send_order_status_update_email

class OrdersCrud:
    def __init__(self, session: AsyncSession, user_id: str):
        self.session = session
        self.user_id = user_id

    def serialize_row(self, row):
        d = dict(row)
        for k, v in d.items():
            if isinstance(v, Enum):
                d[k] = v.value
        return d

    async def add_order(self, payment_method: str = "Online Payment"):
        try:
            async with self.session.begin():
                user_cart = await UserCartCrud(session=self.session, user_id=self.user_id).fetch_user_cart()
                ic(user_cart)
                products = [self.serialize_row(row) for row in user_cart["user_carts"]]
                ic(products)
                
                if not products or len(products) == 0:
                    raise HTTPException(
                        status_code=404,
                        detail="your cart is empty"
                    )

                order_toadd = Orders(
                    user_id=self.user_id,
                    products=products,
                    status=OrderStatusEnum.WAITING,
                    payment_method=payment_method,
                    datetime=datetime.now(timezone.utc)
                )

                self.session.add(order_toadd)
                await self.session.flush()
                new_order_id = order_toadd.id

                # Clear User Cart
                await self.session.execute(delete(UsersCart).where(UsersCart.user_id == self.user_id))

                # Fetch User Name, Email, and Address for Confirmation Email
                user_stmt = select(Users.name, Users.email).where(Users.id == self.user_id)
                user_info = (await self.session.execute(user_stmt)).mappings().first()
                
                addr_stmt = select(UsersAddress.address, UsersAddress.mobile_number).where(UsersAddress.user_id == self.user_id)
                addr_info = (await self.session.execute(addr_stmt)).mappings().first()

                user_name = user_info.get('name') if user_info else "Valued Customer"
                user_email = user_info.get('email') if user_info else None
                delivery_address = addr_info.get('address') if addr_info else "Address on file"
                total_amount = sum(p.get('total_price', (p.get('price', 0) * p.get('quantity', 1))) for p in products)

                # Send rich order confirmation email
                if user_email:
                    try:
                        send_order_confirmation_email(
                            to_email=user_email,
                            user_name=user_name,
                            order_id=new_order_id,
                            products=products,
                            total_amount=total_amount,
                            address=delivery_address,
                            payment_method=payment_method
                        )
                    except Exception as mail_err:
                        ic(f"Could not send order confirmation email: {mail_err}")

                return "User order stored successfully"

        except HTTPException:
            raise

        except Exception as e:
            ic(f"something went wrong while adding user order {e}")
            raise HTTPException(
                status_code=500,
                detail=f"something went wrong while adding user order {e}"
            )

    async def update_order_status(self, order_id: int, order_status: OrderStatusEnum):
        try:
            async with self.session.begin():
                order_sts_toupdate = update(Orders).where(Orders.id == order_id).values(
                    status=order_status
                ).returning(Orders.id, Orders.user_id)

                res = (await self.session.execute(order_sts_toupdate)).first()

                if res:
                    updated_order_id, order_user_id = res
                    
                    # Fetch User Info and Address to send status update email
                    user_stmt = select(Users.name, Users.email).where(Users.id == order_user_id)
                    user_info = (await self.session.execute(user_stmt)).mappings().first()
                    
                    addr_stmt = select(UsersAddress.address).where(UsersAddress.user_id == order_user_id)
                    addr_info = (await self.session.execute(addr_stmt)).mappings().first()

                    if user_info and user_info.get('email'):
                        try:
                            send_order_status_update_email(
                                to_email=user_info.get('email'),
                                user_name=user_info.get('name') or "Customer",
                                order_id=updated_order_id,
                                status=order_status.value if hasattr(order_status, 'value') else str(order_status),
                                address=addr_info.get('address') if addr_info else "Address on file"
                            )
                        except Exception as mail_err:
                            ic(f"Could not send status update email: {mail_err}")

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

    async def delete_order(self, order_id: int):
        try:
            async with self.session.begin():
                order_sts_toupdate = delete(Orders).where(Orders.id == order_id).returning(Orders.id)
                order_id = (await self.session.execute(order_sts_toupdate)).scalar_one_or_none()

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

    async def fetch_order(self, isfor_all_orders: bool = False):
        try:
            execute_statement = select(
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
                Users, Orders.user_id == Users.id, isouter=True
            ).join(
                UsersAddress, UsersAddress.user_id == Orders.user_id, isouter=True
            )

            if isfor_all_orders:
                return (await self.session.execute(execute_statement.order_by(Orders.datetime.desc()))).mappings().all()

            return (await self.session.execute(execute_statement.where(Orders.user_id == self.user_id).order_by(Orders.datetime.desc()))).mappings().all()

        except HTTPException:
            raise

        except Exception as e:
            ic(f"Something went wrong while fetching orders {e}")
            raise HTTPException(
                status_code=500,
                detail=f"Something went wrong while fetching orders {e}"
            )
