from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_current_active_user
from app.models.models import User, JobDescription
from app.schemas.schemas import JobDescription as JobDescriptionSchema
from app.schemas.schemas import JobDescriptionCreate

router = APIRouter(tags=["Job Descriptions"])

@router.post("/upload_jd", response_model=JobDescriptionSchema)
def upload_job_description(
    job_description: JobDescriptionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Submit a job description
    """
    # Create job description entry in database
    db_job_description = JobDescription(
        user_id=current_user.id,
        title=job_description.title,
        content=job_description.content
    )
    
    db.add(db_job_description)
    db.commit()
    db.refresh(db_job_description)
    
    return db_job_description

@router.get("/job_descriptions", response_model=List[JobDescriptionSchema])
def get_job_descriptions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all job descriptions submitted by the current user
    """
    job_descriptions = db.query(JobDescription).filter(
        JobDescription.user_id == current_user.id
    ).all()
    
    return job_descriptions

@router.get("/job_descriptions/{jd_id}", response_model=JobDescriptionSchema)
def get_job_description(
    jd_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get a specific job description by ID
    """
    job_description = db.query(JobDescription).filter(
        JobDescription.id == jd_id,
        JobDescription.user_id == current_user.id
    ).first()
    
    if not job_description:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job description not found"
        )
    
    return job_description

@router.put("/job_descriptions/{jd_id}", response_model=JobDescriptionSchema)
def update_job_description(
    jd_id: int,
    job_description_update: JobDescriptionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Update a job description by ID
    """
    db_job_description = db.query(JobDescription).filter(
        JobDescription.id == jd_id,
        JobDescription.user_id == current_user.id
    ).first()
    
    if not db_job_description:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job description not found"
        )
    
    # Update job description
    db_job_description.title = job_description_update.title
    db_job_description.content = job_description_update.content
    
    db.commit()
    db.refresh(db_job_description)
    
    return db_job_description

@router.delete("/job_descriptions/{jd_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job_description(
    jd_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete a job description by ID
    """
    job_description = db.query(JobDescription).filter(
        JobDescription.id == jd_id,
        JobDescription.user_id == current_user.id
    ).first()
    
    if not job_description:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job description not found"
        )
    
    # Delete the job description
    db.delete(job_description)
    db.commit()
    
    return None
