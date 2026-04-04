import csv
import os
from fastapi import APIRouter, HTTPException
from elasticsearch import helpers, ApiError
from app.services.es_service import es, INDEX

router = APIRouter()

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
