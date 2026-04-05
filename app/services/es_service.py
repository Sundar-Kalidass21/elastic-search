from elasticsearch import Elasticsearch
from app.core.config import settings

es = Elasticsearch(settings.ES_URL)
INDEX = settings.ES_INDEX

def create_product(data):
    return es.index(index=INDEX, document=data)

def get_product(product_id):
    return es.get(index=INDEX, id=product_id)

def delete_product(product_id):
    return es.delete(index=INDEX, id=product_id)

def update_product(product_id, data):
    return es.update(index=INDEX, id=product_id, body={"doc": data})

def search_products(
    query: str | None = None,
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    sort: str | None = None,
    page: int = 1,
    size: int = 10,
) -> dict:
    """Perform a smart search with optional filters, sorting, and pagination.
    - `query` uses fuzzy matching on the `name` field.
    - `category` filters by exact category.
    - `min_price`/`max_price` filter by price range.
    - `sort` can be "price_asc" or "price_desc" (defaults to relevance).
    - `page`/`size` control pagination.
    """
    must_clauses = []
    if query:
        must_clauses.append({
            "match": {
                "name": {
                    "query": query,
                    "fuzziness": "AUTO"
                }
            }
        })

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
        "query": {
            "bool": {
                "must": must_clauses,
                "filter": filter_clauses
            }
        },
        "from": (page - 1) * size,
        "size": size
    }

    if sort:
        direction = "asc" if sort.endswith("_asc") else "desc"
        field = sort.split("_")[0]
        body["sort"] = [{field: {"order": direction}}]

    return es.search(index=INDEX, body=body)


def product_exists(product_id: str) -> bool:
    """Return True if a product with the given ID exists in the index."""
    return es.exists(index=INDEX, id=product_id)