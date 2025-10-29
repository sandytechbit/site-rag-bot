import logging
from typing import List, Dict, Any
from sqlalchemy.orm import Session
import openai
from datetime import datetime
import numpy as np
from app.db.models import EvaluationSet, EvaluationQuestion, EvaluationResult
from app.core.config import settings
from app.retrieval.vector_store import VectorStore

logger = logging.getLogger(__name__)

# Configure OpenAI API key
openai.api_key = settings.OPENAI_API_KEY

def calculate_similarity(text1: str, text2: str) -> float:
    """
    Calculate semantic similarity between two texts using embeddings.
    """
    try:
        # Create embeddings for both texts
        response1 = openai.Embedding.create(
            input=text1,
            model="text-embedding-ada-002"
        )
        embedding1 = response1['data'][0]['embedding']
        
        response2 = openai.Embedding.create(
            input=text2,
            model="text-embedding-ada-002"
        )
        embedding2 = response2['data'][0]['embedding']
        
        # Calculate cosine similarity
        embedding1_np = np.array(embedding1)
        embedding2_np = np.array(embedding2)
        
        dot_product = np.dot(embedding1_np, embedding2_np)
        norm1 = np.linalg.norm(embedding1_np)
        norm2 = np.linalg.norm(embedding2_np)
        
        similarity = dot_product / (norm1 * norm2)
        
        return float(similarity)
    
    except Exception as e:
        logger.error(f"Error calculating similarity: {str(e)}")
        return 0.0

def exact_match_evaluation(expected: str, actual: str) -> bool:
    """
    Simple exact match evaluation (case-insensitive).
    """
    return expected.lower().strip() == actual.lower().strip()

def semantic_evaluation(expected: str, actual: str, threshold: float = 0.8) -> bool:
    """
    Semantic evaluation using embedding similarity.
    """
    similarity = calculate_similarity(expected, actual)
    return similarity >= threshold

async def generate_answer_for_question(question: str, db: Session) -> str:
    """
    Generate an answer for a question using the RAG system.
    """
    try:
        # Initialize vector store
        vector_store = VectorStore(db)
        
        # Get relevant documents
        retrieved_docs = vector_store.similarity_search(question, k=settings.TOP_K_RETRIEVAL)
        
        # Prepare context from retrieved documents
        context = ""
        for doc in retrieved_docs:
            context += f"\nContent: {doc['content']}\nSource: {doc['document_title']} ({doc['document_url']})\n"
        
        # Create system message with context
        system_message = f"""You are a helpful assistant that answers questions based on the provided context. 
        If you don't know the answer, say 'I don't have enough information to answer this question.'
        
        Here is the context from relevant documents:
        {context}
        """
        
        # Generate response using OpenAI
        messages = [
            {"role": "system", "content": system_message},
            {"role": "user", "content": question}
        ]
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=500,
            temperature=0.0  # Use deterministic output for evaluation
        )
        
        answer = response.choices[0].message.content
        return answer
        
    except Exception as e:
        logger.error(f"Error generating answer: {str(e)}")
        return "Error generating answer"

async def evaluate_question(question: EvaluationQuestion, db: Session) -> EvaluationResult:
    """
    Evaluate a single question and return the result.
    """
    try:
        # Generate answer using RAG system
        actual_answer = await generate_answer_for_question(question.question, db)
        
        # Calculate similarity score
        similarity_score = calculate_similarity(question.expected_answer, actual_answer)
        
        # Determine if answer is correct (using semantic evaluation)
        is_correct = semantic_evaluation(question.expected_answer, actual_answer)
        
        # Create evaluation result
        result = EvaluationResult(
            question_id=question.id,
            actual_answer=actual_answer,
            is_correct=is_correct,
            similarity_score=similarity_score,
            created_at=datetime.utcnow()
        )
        
        return result
    
    except Exception as e:
        logger.error(f"Error evaluating question: {str(e)}")
        # Return a failed result
        return EvaluationResult(
            question_id=question.id,
            actual_answer="Error during evaluation",
            is_correct=False,
            similarity_score=0.0,
            created_at=datetime.utcnow()
        )

async def run_evaluation_set(set_id: int, db: Session) -> None:
    """
    Run evaluation on all questions in a set.
    """
    try:
        # Get all questions for this set
        questions = db.query(EvaluationQuestion).filter(EvaluationQuestion.evaluation_set_id == set_id).all()
        
        for question in questions:
            # Evaluate the question
            result = await evaluate_question(question, db)
            
            # Save result to database
            db.add(result)
            db.commit()
            
        logger.info(f"Completed evaluation for set {set_id} with {len(questions)} questions")
    
    except Exception as e:
        db.rollback()
        logger.error(f"Error running evaluation set {set_id}: {str(e)}")