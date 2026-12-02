from sqlalchemy import Integer,String,Boolean,Column,Enum,ARRAY,ForeignKey,LargeBinary,TIMESTAMP
from sqlalchemy.orm import relationship
from configs.pg_config import Base

class UsersAddress(Base):
    __tablename__="users_address"
    id=Column(Integer,primary_key=True,autoincrement=True,index=True)
    user_id=Column(String,ForeignKey('users.id',ondelete="CASCADE"),nullable=False)
    address=Column(String,nullable=False)
    mobile_number=Column(String,nullable=False)
    datetime=Column(TIMESTAMP(timezone=True),nullable=False)

    user=relationship("Users",back_populates='user_address')

class UsersCart(Base):
    __tablename__="users_cart"
    id=Column(Integer,primary_key=True,autoincrement=True,index=True)
    user_id=Column(String,ForeignKey('users.id',ondelete="CASCADE"),nullable=False)
    product_id=Column(String)
    quantity=Column(Integer)
    total_price=Column(Integer)
    custom_instruction=Column(String,nullable=True)
    datetime=Column(TIMESTAMP(timezone=True),nullable=False)

    user=relationship("Users",back_populates='user_cart')

class Users(Base):
    __tablename__="users"
    id = Column(String,primary_key=True,index=True)
    name = Column(String)
    email=Column(String)
    profile_pic_url=Column(String)
    datetime=Column(TIMESTAMP(timezone=True),nullable=False)

    user_address=relationship('UsersAddress',back_populates='user',cascade='all, delete-orphan')
    user_cart=relationship('UsersCart',back_populates='user',cascade='all, delete-orphan')
    user_order=relationship('Orders',back_populates='user')