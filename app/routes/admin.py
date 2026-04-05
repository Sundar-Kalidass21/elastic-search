import csv
import os
from fastapi import APIRouter, HTTPException
from elasticsearch import helpers, ApiError
from app.services.es_service import es, INDEX, ANALYTICS_INDEX, bulk_upload_sales, get_index_count

router = APIRouter()

@router.get("/stats")
def get_stats():
    """Get document counts for all indices."""
    return {
        "products_count": get_index_count(INDEX),
        "sales_analytics_count": get_index_count(ANALYTICS_INDEX)
    }

@router.post("/upload")
def bulk_upload():
    try:
        file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "products.csv")
        actions = []
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="products.csv not found")
            
        with open(file_path, mode="r", encoding="utf-8", errors="replace") as file:
            reader = csv.DictReader(file)
            for row in reader:
                try:
                    price_str = str(row["price"]).replace("$", "").replace(",", "").strip()
                    row["price"] = float(price_str) if price_str else 0.0
                except (ValueError, KeyError, TypeError):
                    continue  # skip invalid prices for now
                
                doc_id = row.pop("id", None)
                if not doc_id:
                    continue
                
                action = {
                    "_index": INDEX,
                    "_id": doc_id,
                    "_source": row
                }
                actions.append(action)
                
        helpers.bulk(es, actions)
        return {"message": f"Successfully ingested {len(actions)} products from CSV!"}
    except ApiError as e:
        raise HTTPException(status_code=500, detail=f"Elasticsearch API Error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")

# New endpoint for uploading sales data into analytics index
@router.post("/upload-sales")
def upload_sales():
    """Upload Amazon sales CSV into the analytics index."""
    try:
        bulk_upload_sales()
        return {"message": "Sales data uploaded successfully."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload sales data: {str(e)}")
