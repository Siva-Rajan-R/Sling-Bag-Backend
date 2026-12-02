from typing import Optional,List
from pydantic import BaseModel
from input_formats.dicts import product_dict

class UserAddressSchema(BaseModel):
    address:str
    mobile_number:str

class UserCartSchema(BaseModel):
    product_id:str
    quantity:int
    custom_instruction:Optional[str]=None