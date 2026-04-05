from pydantic import BaseModel
from typing import Optional

class SearchParams(BaseModel):
    q: Optional[str] = None
    category: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    sort: Optional[str] = None
    page: int = 1
    size: int = 10
