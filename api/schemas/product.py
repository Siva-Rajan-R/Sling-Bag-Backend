from typing import Optional,List
from pydantic import BaseModel

class ProductDeleteSchema(BaseModel):
    product_id:str