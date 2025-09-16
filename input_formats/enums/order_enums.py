from enum import Enum

class OrderStatusEnum(Enum):
    WAITING="waiting"
    OUT_FOR_DELIVERY="out for delivery"
    DELIVERED="delivered"
    ORDER_PLACED='order placed'
    CANCELED='canceled'
    SHIPPED='shipped'