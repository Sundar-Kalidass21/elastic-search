from fastapi import APIRouter, HTTPException, status
from elasticsearch import NotFoundError, ApiError
from app.models.product import Product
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
    try:
        return get_product(id)
    except NotFoundError:
        raise HTTPException(status_code=404, detail="Product not found")
    except ApiError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/products/{id}")
def delete(id: str):
    try:
        delete_product(id)
        return {"message": "Product deleted successfully"}
    except NotFoundError:
        raise HTTPException(status_code=404, detail="Product not found")
    except ApiError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/products/{id}")
def update(id: str, product: Product):
    try:
        update_product(id, product.dict())
        return {"message": "Product updated successfully"}
    except NotFoundError:
        raise HTTPException(status_code=404, detail="Product not found")
    except ApiError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/search")
def search(q: str):
    try:
        return search_products(q)
    except ApiError as e:
        raise HTTPException(status_code=500, detail=str(e))