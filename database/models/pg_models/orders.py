from sqlalchemy import Integer,String,Boolean,Column,Enum,ARRAY,ForeignKey,LargeBinary,TIMESTAMP
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from configs.pg_config import Base
from input_formats.enums.order_enums import OrderStatusEnum
from input_formats.dicts.product_dict import ProductDict

class Orders(Base):
    __tablename__="orders"
    id=Column(Integer,primary_key=True,autoincrement=True)
    user_id=Column(String,ForeignKey('users.id',ondelete="CASCADE"),nullable=False)
    products=Column(JSONB,default=list,nullable=False) #{'product_id','qauntity',total_price'}
    status=Column(Enum(OrderStatusEnum),nullable=False)
    payment_method=Column(String,nullable=False,default="COD")
    datetime=Column(TIMESTAMP(timezone=True),nullable=False)

    user=relationship("Users",back_populates='user_order')