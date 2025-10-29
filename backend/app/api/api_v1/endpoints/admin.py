from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict, Any
from pydantic import BaseModel
from app.db.base import get_db
from app.db.models import Document, Chunk, Embedding, QueryLog, EvaluationSet, EvaluationQuestion, EvaluationResult
from datetime import datetime, timedelta
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

class AnalyticsSummary(BaseModel):
    total_queries: int
    out_of_domain_queries: int
    total_documents: int
    total_chunks: int
    average_chunks_per_document: float

class EvaluationSetCreate(BaseModel):
    name: str
    description: str

class EvaluationQuestionCreate(BaseModel):
    question: str
    expected_answer: str
    evaluation_set_id: int

class EvaluationResultCreate(BaseModel):
    question_id: int
    actual_answer: str
    is_correct: bool
    similarity_score: float

@router.get("/analytics", response_model=AnalyticsSummary)
async def get_analytics(db: Session = Depends(get_db)):
    """
    Get analytics summary for the dashboard.
    """
    try:
        # Count total queries and out of domain queries
        total_queries = db.query(func.count(QueryLog.id)).scalar() or 0
        out_of_domain_queries = db.query(func.count(QueryLog.id)).filter(QueryLog.is_out_of_domain == True).scalar() or 0
        
        # Count documents and chunks
        total_documents = db.query(func.count(Document.id)).scalar() or 0
        total_chunks = db.query(func.count(Chunk.id)).scalar() or 0
        
        # Calculate average chunks per document
        average_chunks_per_document = total_chunks / total_documents if total_documents > 0 else 0
        
        return {
            "total_queries": total_queries,
            "out_of_domain_queries": out_of_domain_queries,
            "total_documents": total_documents,
            "total_chunks": total_chunks,
            "average_chunks_per_document": average_chunks_per_document
        }
    
    except Exception as e:
        logger.error(f"Error getting analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting analytics: {str(e)}")

@router.get("/query-logs")
async def get_query_logs(limit: int = 100, db: Session = Depends(get_db)):
    """
    Get recent query logs for the dashboard.
    """
    try:
        logs = db.query(QueryLog).order_by(QueryLog.timestamp.desc()).limit(limit).all()
        return logs
    
    except Exception as e:
        logger.error(f"Error getting query logs: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting query logs: {str(e)}")

@router.get("/documents")
async def get_documents(db: Session = Depends(get_db)):
    """
    Get all documents with their chunk counts.
    """
    try:
        # Query documents with chunk counts
        result = db.query(
            Document,
            func.count(Chunk.id).label('chunk_count')
        ).outerjoin(
            Chunk, Document.id == Chunk.document_id
        ).group_by(
            Document.id
        ).all()
        
        # Format the response
        documents = []
        for doc, chunk_count in result:
            documents.append({
                "id": doc.id,
                "title": doc.title,
                "url": doc.url,
                "created_at": doc.created_at.isoformat(),
                "chunk_count": chunk_count
            })
        
        return documents
    
    except Exception as e:
        logger.error(f"Error getting documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting documents: {str(e)}")

# Evaluation Set Endpoints
@router.post("/evaluation-sets")
async def create_evaluation_set(
    evaluation_set: EvaluationSetCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new evaluation set.
    """
    try:
        new_set = EvaluationSet(
            name=evaluation_set.name,
            description=evaluation_set.description,
            created_at=datetime.utcnow()
        )
        db.add(new_set)
        db.commit()
        db.refresh(new_set)
        return new_set
    
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating evaluation set: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error creating evaluation set: {str(e)}")

@router.get("/evaluation-sets")
async def get_evaluation_sets(db: Session = Depends(get_db)):
    """
    Get all evaluation sets.
    """
    try:
        sets = db.query(EvaluationSet).all()
        return sets
    
    except Exception as e:
        logger.error(f"Error getting evaluation sets: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting evaluation sets: {str(e)}")

@router.post("/evaluation-questions")
async def create_evaluation_question(
    question: EvaluationQuestionCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new evaluation question.
    """
    try:
        # Check if evaluation set exists
        eval_set = db.query(EvaluationSet).filter(EvaluationSet.id == question.evaluation_set_id).first()
        if not eval_set:
            raise HTTPException(status_code=404, detail=f"Evaluation set with ID {question.evaluation_set_id} not found")
        
        new_question = EvaluationQuestion(
            question=question.question,
            expected_answer=question.expected_answer,
            evaluation_set_id=question.evaluation_set_id,
            created_at=datetime.utcnow()
        )
        db.add(new_question)
        db.commit()
        db.refresh(new_question)
        return new_question
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating evaluation question: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error creating evaluation question: {str(e)}")

@router.get("/evaluation-questions/{set_id}")
async def get_evaluation_questions(set_id: int, db: Session = Depends(get_db)):
    """
    Get all evaluation questions for a specific set.
    """
    try:
        questions = db.query(EvaluationQuestion).filter(EvaluationQuestion.evaluation_set_id == set_id).all()
        return questions
    
    except Exception as e:
        logger.error(f"Error getting evaluation questions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting evaluation questions: {str(e)}")

@router.post("/run-evaluation/{set_id}")
async def run_evaluation(
    set_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Run evaluation on a specific evaluation set.
    """
    from app.evaluation.evaluator import run_evaluation_set
    
    try:
        # Check if evaluation set exists
        eval_set = db.query(EvaluationSet).filter(EvaluationSet.id == set_id).first()
        if not eval_set:
            raise HTTPException(status_code=404, detail=f"Evaluation set with ID {set_id} not found")
        
        # Run evaluation in background
        background_tasks.add_task(run_evaluation_set, set_id, db)
        
        return {"message": f"Evaluation started for set '{eval_set.name}'"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting evaluation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error starting evaluation: {str(e)}")

@router.get("/evaluation-results/{set_id}")
async def get_evaluation_results(set_id: int, db: Session = Depends(get_db)):
    """
    Get evaluation results for a specific set.
    """
    try:
        # Get questions for this set
        questions = db.query(EvaluationQuestion).filter(EvaluationQuestion.evaluation_set_id == set_id).all()
        
        results = []
        for question in questions:
            # Get the latest result for each question
            result = db.query(EvaluationResult).filter(
                EvaluationResult.question_id == question.id
            ).order_by(
                EvaluationResult.created_at.desc()
            ).first()
            
            results.append({
                "question_id": question.id,
                "question": question.question,
                "expected_answer": question.expected_answer,
                "actual_answer": result.actual_answer if result else None,
                "is_correct": result.is_correct if result else None,
                "similarity_score": result.similarity_score if result else None,
                "created_at": result.created_at.isoformat() if result else None
            })
        
        return results
    
    except Exception as e:
        logger.error(f"Error getting evaluation results: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting evaluation results: {str(e)}")