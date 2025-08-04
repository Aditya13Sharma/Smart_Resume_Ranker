import os
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import Base, engine
from app.core.auth import get_current_active_user
from app.routers import auth, resumes, job_descriptions, rankings

# Create the database tables
Base.metadata.create_all(bind=engine)

# Create upload directory if it doesn't exist
os.makedirs(settings.UPLOAD_DIRECTORY, exist_ok=True)

# Initialize FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api")
app.include_router(resumes.router, prefix="/api", dependencies=[Depends(get_current_active_user)])
app.include_router(job_descriptions.router, prefix="/api", dependencies=[Depends(get_current_active_user)])
app.include_router(rankings.router, prefix="/api", dependencies=[Depends(get_current_active_user)])

@app.get("/")
def read_root():
    return {
        "message": "Welcome to Smart Resume Ranker API",
        "version": settings.PROJECT_VERSION,
        "docs_url": "/docs"
    }

@app.get("/api/health")
def health_check():
    return {"status": "healthy"}
