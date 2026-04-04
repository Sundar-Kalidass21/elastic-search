import os

class Settings:
    ES_URL: str = os.getenv("ES_URL", "http://localhost:9200")
    ES_INDEX: str = os.getenv("ES_INDEX", "products")

settings = Settings()
