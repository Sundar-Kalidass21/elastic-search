from fastapi import FastAPI
from app.routes.search import router as search_router
from app.routes.admin import router as admin_router

app = FastAPI()

app.include_router(search_router)
app.include_router(admin_router, prefix="/admin", tags=["admin"])