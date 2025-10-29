from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from pydantic import BaseModel
from app.db.base import get_db
from app.retrieval.vector_store import VectorStore
from app.db.models import QueryLog
import openai
import logging
from datetime import datetime
from app.core.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

# Configure OpenAI API key
openai.api_key = settings.OPENAI_API_KEY

class ChatRequest(BaseModel):
    query: str
    history: List[Dict[str, str]] = []
    max_tokens: int = 500
    temperature: float = 0.7

class ChatResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]] = []
    is_out_of_domain: bool = False

@router.post("/query", response_model=ChatResponse)
async def chat_query(
    request: ChatRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Process a chat query using RAG (Retrieval Augmented Generation).
    """
    try:
        # Initialize vector store
        vector_store = VectorStore(db)
        
        # Check if query is in domain
        is_out_of_domain = not vector_store.is_query_in_domain(request.query)
        
        # Get relevant documents
        retrieved_docs = vector_store.similarity_search(request.query, k=settings.TOP_K_RETRIEVAL)
        
        # Log the query
        query_log = QueryLog(
            query=request.query,
            timestamp=datetime.utcnow(),
            is_out_of_domain=is_out_of_domain
        )
        db.add(query_log)
        db.commit()
        
        # If query is out of domain, return appropriate response
        if is_out_of_domain:
            return ChatResponse(
                answer="I'm sorry, but your question appears to be outside the scope of my knowledge base. Could you please ask something related to the documents I have been trained on?",
                sources=[],
                is_out_of_domain=True
            )
        
        # Prepare context from retrieved documents
        context = ""
        sources = []
        
        for doc in retrieved_docs:
            context += f"\nContent: {doc['content']}\nSource: {doc['document_title']} ({doc['document_url']})\n"
            sources.append({
                "document_id": doc["document_id"],
                "document_title": doc["document_title"],
                "document_url": doc["document_url"],
                "similarity": doc["similarity"]
            })
        
        # Prepare conversation history
        conversation = []
        for msg in request.history:
            conversation.append({"role": msg["role"], "content": msg["content"]})
        
        # Create system message with context
        system_message = f"""You are a helpful assistant that answers questions based on the provided context. 
        If you don't know the answer, say 'I don't have enough information to answer this question.'
        Always cite your sources at the end of your answer.
        
        Here is the context from relevant documents:
        {context}
        """
        
        # Add system message and user query
        messages = [
            {"role": "system", "content": system_message},
            *conversation,
            {"role": "user", "content": request.query}
        ]
        
        # Generate response using OpenAI
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=request.max_tokens,
            temperature=request.temperature
        )
        
        answer = response.choices[0].message.content
        
        return ChatResponse(
            answer=answer,
            sources=sources,
            is_out_of_domain=False
        )
        
    except Exception as e:
        logger.error(f"Error processing chat query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing chat query: {str(e)}")