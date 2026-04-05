from pydantic import BaseModel
from typing import Optional

class DataModel(BaseModel):
    """Core data model representing a product record stored in Elasticsearch.
    Includes the document ID and all searchable fields.
    """
    id: str
    name: str
    category: str
    price: float
    description: Optional[str] = None
