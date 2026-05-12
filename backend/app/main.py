from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import Base, engine
from app.api.routes import auth, residents, billing, nursing, health_records, portal, ai_query, beds, dashboard
import app.models  # ensure all models are registered

Base.metadata.create_all(bind=engine)

app = FastAPI(title="养老院管理系统 API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(residents.router, prefix="/api")
app.include_router(billing.router, prefix="/api")
app.include_router(nursing.router, prefix="/api")
app.include_router(health_records.router, prefix="/api")
app.include_router(portal.router, prefix="/api")
app.include_router(ai_query.router, prefix="/api")
app.include_router(beds.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")


@app.get("/")
def root():
    return {"message": "养老院管理系统 API", "docs": "/docs"}
