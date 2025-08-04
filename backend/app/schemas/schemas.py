from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, validator


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str


class UserCreate(UserBase):
    password: str
    
    @validator('password')
    def password_strength(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserInDB(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        orm_mode = True


class User(UserInDB):
    pass


# Token Schemas
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: Optional[int] = None


# Resume Schemas
class ResumeBase(BaseModel):
    candidate_name: Optional[str] = None


class ResumeCreate(ResumeBase):
    pass


class ResumeInDB(ResumeBase):
    id: int
    user_id: int
    filename: str
    created_at: datetime
    
    class Config:
        orm_mode = True


class Resume(ResumeInDB):
    pass


class ResumeDetail(Resume):
    content: str


# Job Description Schemas
class JobDescriptionBase(BaseModel):
    title: str
    content: str


class JobDescriptionCreate(JobDescriptionBase):
    pass


class JobDescriptionInDB(JobDescriptionBase):
    id: int
    user_id: int
    created_at: datetime
    
    class Config:
        orm_mode = True


class JobDescription(JobDescriptionInDB):
    pass


# Resume Ranking Schemas
class ResumeRankingBase(BaseModel):
    resume_id: int
    job_description_id: int
    relevance_score: float


class ResumeRankingCreate(ResumeRankingBase):
    pass


class ResumeRankingInDB(ResumeRankingBase):
    id: int
    created_at: datetime
    
    class Config:
        orm_mode = True


class ResumeRanking(ResumeRankingInDB):
    pass


class RankedResumeResponse(BaseModel):
    resume_id: int
    filename: str
    candidate_name: Optional[str]
    relevance_score: float
    
    class Config:
        orm_mode = True


class RankedResumeListResponse(BaseModel):
    job_description_id: int
    job_title: str
    ranked_resumes: List[RankedResumeResponse]
