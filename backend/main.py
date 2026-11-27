import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from db.database import engine
from db import models
from api.auth import router as auth_router
from api.od import router as od_router
from api.pass_routes import router as pass_router

# Create all tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="OD Regulation & Attendance Synchronization System",
    description="Autonomous multi-agent system for college OD management",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(od_router)
app.include_router(pass_router)

os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.get("/")
def root():
    return {"message": "OD System API is running", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}
