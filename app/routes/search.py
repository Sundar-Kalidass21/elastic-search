from fastapi import APIRouter, HTTPException, status
from elasticsearch import NotFoundError, ApiError
from app.models.product import Product
from app.models.search import SearchParams
from app.services.es_service import *

router = APIRouter()

@router.post("/products", status_code=status.HTTP_201_CREATED)
def create(product: Product):
    try:
        res = create_product(product.dict())
        return {"message": "Product created", "id": res["_id"]}
    except ApiError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/products/{id}")
def get(id: str):
    if not product_exists(id):
        raise HTTPException(status_code=404, detail="Product not found")
    try:
        return get_product(id)
    except ApiError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/products/{id}")
def delete(id: str):
    if not product_exists(id):
        raise HTTPException(status_code=404, detail="Product not found")
    try:
        delete_product(id)
        return {"message": "Product deleted successfully"}
    except ApiError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/products/{id}")
def update(id: str, product: Product):
    if not product_exists(id):
        raise HTTPException(status_code=404, detail="Product not found")
    try:
        update_product(id, product.dict())
        return {"message": "Product updated successfully"}
    except ApiError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search")
def search(params: SearchParams):
    # Validate sort format – must be "field_asc" or "field_desc"
    if params.sort and "_" not in params.sort:
        raise HTTPException(
            status_code=400,
            detail="Invalid sort parameter. Use '<field>_asc' or '<field>_desc', e.g., 'price_asc'.",
        )
    try:
        return search_products(
            query=params.q,
            category=params.category,
            min_price=params.min_price,
            max_price=params.max_price,
            sort=params.sort,
            page=params.page,
            size=params.size,
            search_after=params.search_after,
        )
    except ApiError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/semantic-search")
def semantic_search(q: str, size: int = 10):
    try:
        return semantic_search_products(query=q, size=size)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))