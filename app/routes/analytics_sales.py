from fastapi import APIRouter, HTTPException
from elasticsearch import Elasticsearch, helpers
import datetime
from app.services.es_service import es, ANALYTICS_INDEX, get_sales_by_time_range

router = APIRouter()

@router.get("/summary")
def get_summary():
    """Return overall analytics: total revenue, total orders, average price."""
    body = {
        "size": 0,
        "aggs": {
            "total_revenue": {"sum": {"field": "revenue"}},
            "order_count": {"value_count": {"field": "order_id"}},
            "avg_price": {"avg": {"field": "price"}}
        }
    }
    try:
        resp = es.search(index=ANALYTICS_INDEX, body=body)
        aggs = resp.get("aggregations", {})
        return {
            "total_revenue": aggs.get("total_revenue", {}).get("value"),
            "order_count": aggs.get("order_count", {}).get("value"),
            "average_price": aggs.get("avg_price", {}).get("value")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/by-category")
def revenue_by_category():
    """Revenue per product category."""
    body = {
        "size": 0,
        "aggs": {
            "by_category": {
                "terms": {"field": "category", "size": 100},
                "aggs": {"revenue": {"sum": {"field": "revenue"}}}
            }
        }
    }
    try:
        resp = es.search(index=ANALYTICS_INDEX, body=body)
        buckets = resp.get("aggregations", {}).get("by_category", {}).get("buckets", [])
        return {b["key"]: b["revenue"]["value"] for b in buckets}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/monthly")
def monthly_revenue():
    """Monthly revenue trend."""
    body = {
        "size": 0,
        "aggs": {
            "monthly": {
                "date_histogram": {
                    "field": "order_date",
                    "calendar_interval": "month",
                    "format": "yyyy-MM"
                },
                "aggs": {"revenue": {"sum": {"field": "revenue"}}}
            }
        }
    }
    try:
        resp = es.search(index=ANALYTICS_INDEX, body=body)
        buckets = resp.get("aggregations", {}).get("monthly", {}).get("buckets", [])
        return {b["key_as_string"]: b["revenue"]["value"] for b in buckets}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/top-products")
def top_products(limit: int = 10):
    """Top N products by revenue."""
    body = {
        "size": 0,
        "aggs": {
            "top_products": {
                "terms": {"field": "product_id", "size": limit},
                "aggs": {"revenue": {"sum": {"field": "revenue"}}}
            }
        }
    }
    try:
        resp = es.search(index=ANALYTICS_INDEX, body=body)
        buckets = resp.get("aggregations", {}).get("top_products", {}).get("buckets", [])
        return [{"product_id": b["key"], "revenue": b["revenue"]["value"]} for b in buckets]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/range")
def sales_by_range(start_date: str, end_date: str):
    """Get sales metrics for a specific time range."""
    try:
        # Convert string to datetime
        start = datetime.datetime.fromisoformat(start_date)
        end = datetime.datetime.fromisoformat(end_date)
        
        resp = get_sales_by_time_range(start, end)
        aggs = resp.get("aggregations", {})
        
        return {
            "total_revenue": aggs.get("total_revenue", {}).get("value"),
            "average_price": aggs.get("avg_price", {}).get("value"),
            "count": resp.get("hits", {}).get("total", {}).get("value")
        }
    except ValueError:
        raise HTTPException(
            status_code=400, 
            detail="Invalid date format. Use ISO format (e.g., 2023-01-01)."
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
