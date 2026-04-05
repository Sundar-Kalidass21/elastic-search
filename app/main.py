from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.routes.search import router as search_router
from app.routes.admin import router as admin_router
from app.services.es_service import setup_index

@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_index()
    yield

app = FastAPI(lifespan=lifespan)

app.include_router(search_router)
app.include_router(admin_router, prefix="/admin", tags=["admin"])