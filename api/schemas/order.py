from typing import Optional,List
from pydantic import BaseModel
from input_formats.enums.order_enums import OrderStatusEnum

class OrderStatusUpdateSchema(BaseModel):
    order_id:int
    order_status:OrderStatusEnum