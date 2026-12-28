import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import models
from app.database import Base, engine
from app.routers import collections, pay

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Dues Collector API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(collections.router)
app.include_router(pay.router)

if os.environ.get("DEV_MODE") == "true":
    app.include_router(pay.dev_router)


@app.get("/health")
def health():
    return {"status": "ok"}