from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import collections

from app import models
from app.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Dues Collector API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(collections.router)


@app.get("/health")
def health():
    return {"status": "ok"}