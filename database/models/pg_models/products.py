from sqlalchemy import Integer, String, Boolean, Column, ARRAY, ForeignKey, LargeBinary, TIMESTAMP
from sqlalchemy.orm import relationship
from configs.pg_config import Base

class Products(Base):
    __tablename__ = "products"
    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=False)
    price = Column(Integer, nullable=False)
    offer_price = Column(Integer, nullable=True)
    label = Column(String, nullable=True)
    is_customizable = Column(Boolean, default=False, nullable=False)
    category = Column(String, nullable=False)
    image_urls = Column(ARRAY(String), nullable=False)
    is_latest = Column(Boolean, default=False, nullable=False)
    datetime = Column(TIMESTAMP(timezone=True), nullable=False)

    product_image = relationship("ProductsImages", back_populates="product", cascade="all, delete-orphan")

class ProductsImages(Base):
    __tablename__ = "products_images"
    id = Column(String, primary_key=True, index=True)
    product_id = Column(String, ForeignKey('products.id', ondelete="CASCADE"), nullable=False, index=True)
    image = Column(LargeBinary, nullable=False)
    datetime = Column(TIMESTAMP(timezone=True), nullable=False)

    product = relationship("Products", back_populates="product_image")

class StoreSettings(Base):
    __tablename__ = "store_settings"
    id = Column(String, primary_key=True)
    delivery_charge = Column(Integer, default=0, nullable=False)
    free_delivery_above = Column(Integer, default=999, nullable=False)
    return_policy = Column(String, nullable=False)
    refund_policy = Column(String, nullable=False)

class ProductCategories(Base):
    __tablename__ = "product_categories"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True, nullable=False)

class ProductReviews(Base):
    __tablename__ = "product_reviews"
    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(String, ForeignKey('products.id', ondelete="CASCADE"), nullable=False, index=True)
    user_name = Column(String, nullable=False)
    user_email = Column(String, nullable=True)
    rating = Column(Integer, nullable=False)
    comment = Column(String, nullable=False)
    datetime = Column(TIMESTAMP(timezone=True), nullable=False)
