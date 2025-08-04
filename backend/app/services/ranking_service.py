import json
import math
import numpy as np
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.core.config import settings
from app.models.models import Resume, JobDescription, ResumeRanking, Embedding

class RankingService:
    def __init__(self):
        # Initialize TF-IDF vectorizer
        self.vectorizer = TfidfVectorizer(max_features=512, stop_words='english')
        self.fitted = False
        self.documents = []
    
    def get_embedding(self, text: str) -> List[float]:
        """Generate embedding for a given text using TF-IDF"""
        # Add document to collection for fitting
        self.documents.append(text)
        
        # Fit or transform based on state
        if not self.fitted or len(self.documents) > 100:  # Refit periodically
            self.vectorizer.fit(self.documents)
            self.fitted = True
            vectors = self.vectorizer.transform(self.documents).toarray()
            embedding = vectors[-1]  # Get the last document's vector
        else:
            embedding = self.vectorizer.transform([text]).toarray()[0]
        
        # Normalize the embedding
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = embedding / norm
            
        return embedding.tolist()
    
    def calculate_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """Calculate cosine similarity between two embeddings"""
        # Convert to numpy arrays for more efficient calculation
        vec1 = np.array(embedding1).reshape(1, -1)
        vec2 = np.array(embedding2).reshape(1, -1)
        
        # Use sklearn's cosine_similarity function
        similarity = cosine_similarity(vec1, vec2)[0][0]
        
        return float(similarity)
    
    def store_embedding(self, db: Session, resume_id: int = None, job_description_id: int = None, embedding_data: List[float] = None) -> Embedding:
        """Store embedding in the database"""
        embedding = Embedding(
            resume_id=resume_id,
            job_description_id=job_description_id,
            embedding_data=json.dumps(embedding_data)
        )
        db.add(embedding)
        db.commit()
        db.refresh(embedding)
        return embedding
    
    def get_stored_embedding(self, db: Session, resume_id: int = None, job_description_id: int = None) -> List[float]:
        """Retrieve stored embedding from database"""
        if resume_id:
            embedding = db.query(Embedding).filter(Embedding.resume_id == resume_id).first()
        elif job_description_id:
            embedding = db.query(Embedding).filter(Embedding.job_description_id == job_description_id).first()
        else:
            return None
        
        if embedding:
            return json.loads(embedding.embedding_data)
        return None
    
    def rank_resumes(self, db: Session, job_description_id: int, user_id: int) -> List[Dict[str, Any]]:
        """Rank resumes based on similarity to job description"""
        # Get job description
        job_description = db.query(JobDescription).filter(
            JobDescription.id == job_description_id,
            JobDescription.user_id == user_id
        ).first()
        
        if not job_description:
            return []
        
        # Get job description embedding
        jd_embedding = self.get_stored_embedding(db, job_description_id=job_description_id)
        if not jd_embedding:
            jd_embedding = self.get_embedding(job_description.content)
            self.store_embedding(db, job_description_id=job_description_id, embedding_data=jd_embedding)
        
        # Get all resumes for the user
        resumes = db.query(Resume).filter(Resume.user_id == user_id).all()
        
        # Calculate similarity for each resume
        rankings = []
        rankings_to_add = []
        
        for resume in resumes:
            # Get resume embedding
            resume_embedding = self.get_stored_embedding(db, resume_id=resume.id)
            if not resume_embedding:
                resume_embedding = self.get_embedding(resume.content)
                self.store_embedding(db, resume_id=resume.id, embedding_data=resume_embedding)
            
            # Calculate similarity
            similarity = self.calculate_similarity(jd_embedding, resume_embedding)
            
            # Store ranking in database
            ranking = db.query(ResumeRanking).filter(
                ResumeRanking.resume_id == resume.id,
                ResumeRanking.job_description_id == job_description_id
            ).first()
            
            if ranking:
                ranking.relevance_score = similarity
            else:
                rankings_to_add.append(ResumeRanking(
                    resume_id=resume.id,
                    job_description_id=job_description_id,
                    relevance_score=similarity
                ))
            
            # Add to rankings list
            rankings.append({
                "resume_id": resume.id,
                "filename": resume.filename,
                "candidate_name": resume.candidate_name,
                "relevance_score": similarity
            })
        
        # Bulk add new rankings and commit once
        if rankings_to_add:
            db.add_all(rankings_to_add)
        db.commit()
        
        # Sort rankings by relevance score (descending)
        rankings.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        return rankings
