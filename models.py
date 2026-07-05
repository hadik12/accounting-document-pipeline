from pydantic import BaseModel, Field


class PricedLineItem(BaseModel):
    name: str = Field(description="Item or service name")
    quantity: float = Field(default=1, description="Quantity; 1 if not printed")
    unit_price: float = Field(default=0, description="Price per unit as a plain number")


class DeliveryLineItem(BaseModel):
    name: str = Field(description="Item name")
    quantity: float = Field(default=1, description="Quantity delivered")
    unit: str | None = Field(default=None, description="Unit of measure, e.g. pcs, kg, box")
