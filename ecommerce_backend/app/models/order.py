from pydantic import BaseModel, Field
from typing import List
from datetime import datetime
from decimal import Decimal


class OrderItem(BaseModel):
    """Order item data model"""
    product_id: int
    product_name: str
    quantity: int = Field(..., gt=0)
    unit_price: Decimal = Field(decimal_places=2)
    subtotal: Decimal = Field(decimal_places=2)


class Order(BaseModel):
    """Order data model"""
    id: int
    user_id: int
    order_number: str
    total_amount: Decimal = Field(decimal_places=2)
    status: str = Field(default="pending", pattern="^(pending|paid|shipped|delivered|cancelled)$")
    created_at: datetime
    updated_at: datetime
    items: List[OrderItem]


class OrderItemCreate(BaseModel):
    """Order item creation schema"""
    product_id: int
    product_name: str
    quantity: int = Field(..., gt=0)
    unit_price: Decimal = Field(decimal_places=2)
    
    @property
    def subtotal(self) -> Decimal:
        return self.unit_price * self.quantity


class OrderCreate(BaseModel):
    """Order creation schema"""
    user_id: int
    items: List[OrderItemCreate]
    status: str = Field(default="pending", pattern="^(pending|paid|shipped|delivered|cancelled)$")
