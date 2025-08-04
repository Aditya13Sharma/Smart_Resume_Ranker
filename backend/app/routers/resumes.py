import os
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_current_active_user
from app.core.config import settings
from app.models.models import User, Resume
from app.schemas.schemas import Resume as ResumeSchema, ResumeDetail
from app.utils.file_processor import save_upload_file, extract_text_from_resume, validate_file_extension

router = APIRouter(tags=["Resumes"])

@router.post("/upload_resume", response_model=ResumeSchema)
async def upload_resume(
    file: UploadFile = File(...),
    candidate_name: str = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Upload a resume file (PDF or DOCX), extract text, and store in database
    """
    # Validate file extension
    if not validate_file_extension(file.filename):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Unsupported file format. Only PDF and DOCX files are supported."
        )
    
    # Create user-specific upload directory
    user_upload_dir = os.path.join(settings.UPLOAD_DIRECTORY, f"user_{current_user.id}")
    
    try:
        # Save uploaded file
        file_path = await save_upload_file(file, user_upload_dir)
        
        # Extract text from resume
        text_content = extract_text_from_resume(file_path)
        
        # Create resume entry in database
        resume = Resume(
            user_id=current_user.id,
            filename=file.filename,
            content=text_content,
            candidate_name=candidate_name
        )
        
        db.add(resume)
        db.commit()
        db.refresh(resume)
        
        return resume
    except Exception as e:
        # Clean up file if there was an error
        if 'file_path' in locals() and os.path.exists(file_path):
            os.remove(file_path)
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process resume: {str(e)}"
        )

@router.get("/resumes", response_model=List[ResumeSchema])
def get_resumes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get all resumes uploaded by the current user
    """
    resumes = db.query(Resume).filter(Resume.user_id == current_user.id).all()
    return resumes

@router.get("/resumes/{resume_id}", response_model=ResumeDetail)
def get_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get a specific resume by ID
    """
    resume = db.query(Resume).filter(
        Resume.id == resume_id,
        Resume.user_id == current_user.id
    ).first()
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    return resume

@router.delete("/resumes/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete a resume by ID
    """
    resume = db.query(Resume).filter(
        Resume.id == resume_id,
        Resume.user_id == current_user.id
    ).first()
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    # Delete the resume
    db.delete(resume)
    db.commit()
    
    # Try to delete the file if it exists
    try:
        file_path = os.path.join(settings.UPLOAD_DIRECTORY, f"user_{current_user.id}", resume.filename)
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception:
        # Just log the error, don't fail the request
        pass
    
    return None
