from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.routes.search import router as search_router
from app.routes.admin import router as admin_router
from app.routes.sql_route import router as sql_router
from app.services.es_service import setup_index, setup_analytics_index, setup_ingest_pipelines

@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_index()
    setup_analytics_index()
    setup_ingest_pipelines()
    yield

app = FastAPI(lifespan=lifespan)

app.include_router(search_router)
app.include_router(admin_router, prefix="/admin", tags=["admin"])
app.include_router(sql_router, prefix="/sql", tags=["sql"])
from app.routes.analytics_sales import router as analytics_router

app.include_router(analytics_router, prefix="/analytics", tags=["analytics"])