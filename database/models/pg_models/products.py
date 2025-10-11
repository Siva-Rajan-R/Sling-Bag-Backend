from sqlalchemy import Integer,String,Boolean,Column,Enum,ARRAY,ForeignKey,LargeBinary,TIMESTAMP
from sqlalchemy.orm import relationship
from configs.pg_config import Base
from input_formats.enums.product_enums import ProductCategoryEnum

class Products(Base):
    __tablename__="products"
    id=Column(String,primary_key=True,index=True)
    title=Column(String,nullable=False)
    description=Column(String,nullable=False)
    price=Column(Integer,nullable=False)
    category=Column(Enum(ProductCategoryEnum),nullable=False)
    image_urls=Column(ARRAY(String),nullable=False)
    is_latest=Column(Boolean,default=False,nullable=False)
    datetime=Column(TIMESTAMP(timezone=True),nullable=False)

    product_image=relationship("ProductsImages",back_populates="product",cascade="all, delete-orphan")

class ProductsImages(Base):
    __tablename__="products_images"
    id=Column(String,primary_key=True,index=True)
    product_id=Column(String,ForeignKey('products.id',ondelete="CASCADE"),nullable=False,index=True)
    image=Column(LargeBinary,nullable=False)
    datetime=Column(TIMESTAMP(timezone=True),nullable=False)

    product=relationship("Products",back_populates="product_image")

    
