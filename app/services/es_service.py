import csv
from elasticsearch import Elasticsearch, helpers
from app.models.data_model import DataModel
from app.models.sales_data import SalesData
from app.core.config import settings
from typing import get_type_hints
from datetime import datetime
from sentence_transformers import SentenceTransformer

# Initialize the embedding model (local)
# This will download the model (~80MB) on the first run
model = SentenceTransformer('all-MiniLM-L6-v2') 


es = Elasticsearch(settings.ES_URL)
INDEX = settings.ES_INDEX
ANALYTICS_INDEX = settings.ANALYTICS_INDEX

# ---------- Product CRUD ----------
def get_embedding(text: str) -> list[float]:
    """Generate a vector embedding for the given text."""
    return model.encode(text).tolist()

def create_product(data):
    # Generate embedding from name and description
    text_to_embed = f"{data.get('name', '')} {data.get('description', '')}"
    data["embedding"] = get_embedding(text_to_embed)
    return es.index(index=INDEX, document=data)


def get_product(product_id):
    return es.get(index=INDEX, id=product_id)

def delete_product(product_id):
    return es.delete(index=INDEX, id=product_id)

def update_product(product_id, data):
    # Update embedding if name or description changed
    if "name" in data or "description" in data:
        # We need the full doc to re-generate embedding properly if only one changed,
        # but for simplicity we'll just embed what's provided.
        text_to_embed = f"{data.get('name', '')} {data.get('description', '')}"
        data["embedding"] = get_embedding(text_to_embed)
    return es.update(index=INDEX, id=product_id, body={"doc": data})


def product_exists(product_id: str) -> bool:
    """Return True if a product with the given ID exists in the index."""
    return es.exists(index=INDEX, id=product_id)

# ---------- Search ----------
def search_products(
    query: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    sort: str | None = None,
    page: int = 1,
    size: int = 10,
    search_after: list | None = None,
) -> dict:
    """Perform a smart search with optional filters, sorting, and pagination.
    - `query` fuzzy matches `name`
    - `category` exact filter
    - price range filters
    - `sort` e.g. "price_asc"
    - pagination via `page`/`size`
    """
    must_clauses = []
    if query:
        must_clauses.append({"match": {"name": {"query": query, "fuzziness": "AUTO"}}})
    filter_clauses = []
    if category:
        filter_clauses.append({"term": {"category": category}})
    if min_price is not None or max_price is not None:
        price_range = {}
        if min_price is not None:
            price_range["gte"] = min_price
        if max_price is not None:
            price_range["lte"] = max_price
        filter_clauses.append({"range": {"price": price_range}})
    body = {
        "query": {"bool": {"must": must_clauses, "filter": filter_clauses}},
        "from": (page - 1) * size,
        "size": size,
    }
    if sort:
        direction = "asc" if sort.endswith("_asc") else "desc"
        field = sort.split("_")[0]
        # Using name.keyword as tie-breaker since _id fielddata is disabled by default
        body["sort"] = [{field: {"order": direction}}, {"name.keyword": "asc"}]
    else:
        body["sort"] = [{"_score": "desc"}, {"name.keyword": "asc"}]

    if search_after:
        body["search_after"] = search_after
        if "from" in body:
            del body["from"]

    return es.search(index=INDEX, body=body)

# ---------- Semantic Search ----------
def semantic_search_products(query: str, size: int = 10) -> dict:
    """Perform kNN search using vector embeddings."""
    query_vector = get_embedding(query)
    
    body = {
        "knn": {
            "field": "embedding",
            "query_vector": query_vector,
            "k": size,
            "num_candidates": 100
        },
        "_source": ["id", "name", "category", "price", "description"]
    }
    return es.search(index=INDEX, body=body)

# ---------- V10: SQL & Time-Range ----------
def run_sql_query(query: str):
    """Execute search query using Elasticsearch SQL API."""
    return es.sql.query(body={"query": query})

def get_sales_by_time_range(start: datetime, end: datetime):
    """Filter analytics by order_date range."""
    body = {
        "query": {
            "range": {
                "order_date": {
                    "gte": start.isoformat(),
                    "lte": end.isoformat()
                }
            }
        },
        "aggs": {
            "total_revenue": {"sum": {"field": "revenue"}},
            "avg_price": {"avg": {"field": "price"}}
        }
    }
    return es.search(index=ANALYTICS_INDEX, body=body)

# ---------- Mapping generators ----------
def get_product_settings() -> dict:
    """Define index settings including custom analyzers and synonyms."""
    return {
        "analysis": {
            "filter": {
                "synonym_filter": {
                    "type": "synonym",
                    "synonyms": [
                        "phone, smartphone, mobile",
                        "laptop, notebook, computer",
                        "tablet, ipad, pad"
                    ]
                }
            },
            "analyzer": {
                "product_analyzer": {
                    "type": "custom",
                    "tokenizer": "standard",
                    "filter": [
                        "lowercase",
                        "stop",
                        "synonym_filter"
                    ]
                }
            }
        }
    }

def generate_mapping() -> dict:
    """Mapping for product index based on DataModel (excluding `id`).
    Uses 'product_analyzer' for text fields to enable synonyms.
    """
    mapping: dict = {"properties": {}}
    for field_name, field_type in get_type_hints(DataModel).items():
        if field_name == "id":
            continue
        if field_type is str:
            mapping["properties"][field_name] = {
                "type": "text",
                "analyzer": "product_analyzer",
                "fields": {
                    "keyword": {"type": "keyword", "ignore_above": 256}
                }
            }
        elif field_type is float:
            mapping["properties"][field_name] = {"type": "float"}
        elif field_type is int:
            mapping["properties"][field_name] = {"type": "integer"}
        else:
            mapping["properties"][field_name] = {"type": "keyword"}
            
    # Add dense_vector field for semantic search
    mapping["properties"]["embedding"] = {
        "type": "dense_vector",
        "dims": 384,  # all-MiniLM-L6-v2 dimensions
        "index": True,
        "similarity": "l2_norm" # or "cosine"
    }
    return mapping


def generate_sales_mapping() -> dict:
    """Mapping for analytics index based on SalesData.
    Identifiers and categories are mapped as `keyword` for performance.
    """
    mapping: dict = {"properties": {}}
    # These fields should be keyword for aggregations
    keyword_fields = {"order_id", "product_id", "category", "customer_id", "country"}
    
    for field_name, field_type in get_type_hints(SalesData).items():
        if field_type is str:
            if field_name in keyword_fields:
                es_type = "keyword"
            else:
                # product_name etc. - multi-field
                mapping["properties"][field_name] = {
                    "type": "text",
                    "fields": {
                        "keyword": {"type": "keyword", "ignore_above": 256}
                    }
                }
                continue
        elif field_type is float:
            es_type = "float"
        elif field_type is int:
            es_type = "integer"
        elif field_type is datetime:
            es_type = "date"
        else:
            es_type = "keyword"
        mapping["properties"][field_name] = {"type": es_type}
    return mapping

# ---------- Index setup ----------
def setup_index(recreate: bool = False):
    """Create product index with settings and mappings. Recreates if True."""
    if recreate and es.indices.exists(index=INDEX):
        es.indices.delete(index=INDEX)
        print(f"Index '{INDEX}' deleted for recreation.")

    if not es.indices.exists(index=INDEX):
        es.indices.create(
            index=INDEX, 
            body={
                "settings": get_product_settings(),
                "mappings": generate_mapping()
            }
        )
        print(f"Index '{INDEX}' created with custom settings and mapping.")
    else:
        print(f"Index '{INDEX}' already exists.")

def setup_analytics_index(recreate: bool = False):
    """Create analytics (sales) index if missing or if recreate is True."""
    if recreate and es.indices.exists(index=ANALYTICS_INDEX):
        es.indices.delete(index=ANALYTICS_INDEX)
        print(f"Index '{ANALYTICS_INDEX}' deleted for recreation.")
        
    if not es.indices.exists(index=ANALYTICS_INDEX):
        es.indices.create(index=ANALYTICS_INDEX, body={"mappings": generate_sales_mapping()})
        print(f"Analytics index '{ANALYTICS_INDEX}' created with mapping.")
    else:
        print(f"Analytics index '{ANALYTICS_INDEX}' already exists.")

# ---------- Bulk upload for sales data ----------
def bulk_upload_sales(csv_path: str = "data/amazon_sales_dataset.csv"):
    """Ingest the Amazon sales CSV into the analytics index.
    Rows are converted to match the SalesData model.
    """
    actions = []
    with open(csv_path, mode="r", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                row["price"] = float(row.get("price", 0))
                row["quantity"] = int(row.get("quantity", 0))
                row["order_date"] = datetime.fromisoformat(row.get("order_date"))
                row["revenue"] = row["price"] * row["quantity"]
                doc_id = row.get("order_id")
                if not doc_id:
                    continue
                actions.append({"_index": ANALYTICS_INDEX, "_id": doc_id, "_source": row})
            except Exception:
                continue
    if actions:
        helpers.bulk(es, actions)
        print(f"Ingested {len(actions)} sales records into {ANALYTICS_INDEX}.")

def get_index_count(index_name: str) -> int:
    """Return the total number of documents in the specified index."""
    try:
        res = es.count(index=index_name)
        return res.get("count", 0)
    except Exception:
        return 0

# ---------- V7: Admin & Pipelines ----------
def setup_ingest_pipelines():
    """Create or update ingest pipelines for automated transformations."""
    pipeline_id = "data_cleanup_pipeline"
    body = {
        "description": "Add timestamp and normalize fields",
        "processors": [
            {
                "set": {
                    "field": "processed_at",
                    "value": "{{{_ingest.timestamp}}}"
                }
            },
            {
                "lowercase": {
                    "field": "category",
                    "ignore_missing": True
                }
            }
        ]
    }
    es.ingest.put_pipeline(id=pipeline_id, body=body)
    print(f"Ingest pipeline '{pipeline_id}' created/updated.")

def reindex_data(source: str, dest: str, pipeline: str | None = None):
    """Migrate data from one index to another, optionally applying a pipeline."""
    body = {
        "source": {"index": source},
        "dest": {"index": dest}
    }
    if pipeline:
        body["dest"]["pipeline"] = pipeline
        
    return es.reindex(body=body, wait_for_completion=True)