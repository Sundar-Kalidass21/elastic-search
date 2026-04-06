import csv
import os
from fastapi import APIRouter, HTTPException
from elasticsearch import helpers, ApiError
from app.services.es_service import es, INDEX, ANALYTICS_INDEX, bulk_upload_sales, get_index_count, reindex_data, setup_ingest_pipelines, get_embedding, setup_index

router = APIRouter()

@router.get("/stats")
def get_stats():
    """Get document counts for all indices."""
    return {
        "products_count": get_index_count(INDEX),
        "sales_analytics_count": get_index_count(ANALYTICS_INDEX)
    }

@router.post("/reindex")
def reindex(source: str, dest: str, use_pipeline: bool = False):
    """Reindex data from source to destination. Optionally applies the cleanup pipeline."""
    try:
        pipeline = "data_cleanup_pipeline" if use_pipeline else None
        res = reindex_data(source, dest, pipeline)
        return {"message": "Reindex complete", "details": res}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/setup-pipelines")
def setup_pipelines():
    """Manually trigger ingest pipeline setup."""
    try:
        setup_ingest_pipelines()
        return {"message": "Ingest pipelines updated successfully."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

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
                
                # Generate embedding from name and description for semantic search
                text_to_embed = f"{row.get('name', '')} {row.get('description', '')}"
                row["embedding"] = get_embedding(text_to_embed)
                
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

@router.post("/recreate-index")
def recreate_index():
    """Drop and recreate the product index with new mappings."""
    try:
        setup_index(recreate=True)
        return {"message": "Index recreated with new mappings (including dense_vector)."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

