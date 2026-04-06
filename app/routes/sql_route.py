from fastapi import APIRouter, HTTPException
from app.models.search import SQLRequest
from app.services.es_service import run_sql_query

router = APIRouter()

@router.post("/query")
def sql_query(request: SQLRequest):
    """Execute raw SQL queries against Elasticsearch."""
    try:
        return run_sql_query(request.query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
