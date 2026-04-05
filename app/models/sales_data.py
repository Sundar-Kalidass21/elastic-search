from pydantic import BaseModel
from datetime import datetime

class SalesData(BaseModel):
    """Model representing a row from the Amazon sales dataset."""
    order_id: str
    product_id: str
    product_name: str
    category: str
    price: float
    quantity: int
    order_date: datetime
    customer_id: str
    country: str
    revenue: float  # price * quantity
