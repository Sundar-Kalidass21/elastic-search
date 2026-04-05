import os

class Settings:
    ES_URL: str = os.getenv("ES_URL", "http://localhost:9200")
    ES_INDEX: str = os.getenv("ES_INDEX", "products")
    ANALYTICS_INDEX: str = os.getenv("ANALYTICS_INDEX", "sales_analytics")

settings = Settings()
