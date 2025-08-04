import csv
import io
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_current_active_user
from app.models.models import User, JobDescription, Resume, ResumeRanking
from app.schemas.schemas import RankedResumeListResponse, RankedResumeResponse
from app.services.ranking_service import RankingService

router = APIRouter(tags=["Rankings"])

# Initialize ranking service
ranking_service = RankingService()

@router.get("/ranked_resumes", response_model=RankedResumeListResponse)
def get_ranked_resumes(
    jd_id: int = Query(..., description="Job Description ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Get ranked list of resumes for a specific job description
    """
    # Check if job description exists and belongs to the user
    job_description = db.query(JobDescription).filter(
        JobDescription.id == jd_id,
        JobDescription.user_id == current_user.id
    ).first()
    
    if not job_description:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job description not found"
        )
    
    # Get ranked resumes
    ranked_resumes = ranking_service.rank_resumes(db, jd_id, current_user.id)
    
    # Prepare response
    response = {
        "job_description_id": jd_id,
        "job_title": job_description.title,
        "ranked_resumes": ranked_resumes
    }
    
    return response

@router.get("/download_csv")
def download_ranked_resumes_csv(
    jd_id: int = Query(..., description="Job Description ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Download ranked resumes as CSV for a specific job description
    """
    # Check if job description exists and belongs to the user
    job_description = db.query(JobDescription).filter(
        JobDescription.id == jd_id,
        JobDescription.user_id == current_user.id
    ).first()
    
    if not job_description:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job description not found"
        )
    
    # Get ranked resumes
    ranked_resumes = ranking_service.rank_resumes(db, jd_id, current_user.id)
    
    # Create CSV file in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(["Rank", "Resume ID", "Filename", "Candidate Name", "Relevance Score"])
    
    # Write data
    for i, resume in enumerate(ranked_resumes, 1):
        writer.writerow([
            i,
            resume["resume_id"],
            resume["filename"],
            resume["candidate_name"] or "N/A",
            f"{resume['relevance_score']:.4f}"
        ])
    
    # Prepare response
    output.seek(0)
    
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment;filename=ranked_resumes_jd_{jd_id}.csv"}
    )
