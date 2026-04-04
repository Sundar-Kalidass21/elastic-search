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

def search_products(query):
    body = {
        "query": {
            "match": {
                "name": query
            }
        }
    }
    return es.search(index=INDEX, body=body)