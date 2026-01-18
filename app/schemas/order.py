from pydantic import BaseModel, Field, field_validator
from typing import Optional
from uuid import UUID


class OrderItemAddRequest(BaseModel):
    
    order_id: UUID = Field(..., description="ID заказа")
    nomenclature_id: UUID = Field(..., description="ID номенклатуры")
    quantity: int = Field(..., ge=0, le=1000, description="Количество товара (0-1000)")
    
    @field_validator("quantity")
    @classmethod
    def validate_quantity(cls, v: int) -> int:
        if v < 0:
            raise ValueError("Количество не может быть отрицательным")
        if v > 1000:
            raise ValueError("Количество товара не может превышать 1000")
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "order_id": "123e4567-e89b-12d3-a456-426614174000",
                "nomenclature_id": "123e4567-e89b-12d3-a456-426614174001",
                "quantity": 5
            }
        }


class OrderItemResponse(BaseModel):
    
    id: UUID
    order_id: UUID
    nomenclature_id: UUID
    nomenclature_name: str
    quantity: int
    price: float
    total: float  # quantity * price
    
    class Config:
        from_attributes = True


class OrderItemUpdateResponse(BaseModel):
    
    message: str
    order_item: OrderItemResponse
    order_total: float
