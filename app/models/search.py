from pydantic import BaseModel
from typing import Optional, List, Any

class SearchParams(BaseModel):
    q: Optional[str] = None
    category: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    sort: Optional[str] = None
    page: int = 1
    size: int = 10
    search_after: Optional[List[Any]] = None

class SQLRequest(BaseModel):
    query: str
