from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from app.db.base import get_db
from app.embeddings.processor import process_text
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

class TextEmbedRequest(BaseModel):
    text: str

class EmbeddingResponse(BaseModel):
    chunk_ids: List[int]
    message: str

@router.post("/embed-text", response_model=EmbeddingResponse)
async def embed_text(
    request: TextEmbedRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Process and embed a text directly (paste-to-embed feature).
    """
    try:
        chunk_ids = process_text(request.text, db)
        return {
            "chunk_ids": chunk_ids,
            "message": f"Successfully embedded text into {len(chunk_ids)} chunks"
        }
    except Exception as e:
        logger.error(f"Error embedding text: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error embedding text: {str(e)}")

@router.post("/reindex/{document_id}")
async def reindex_document(
    document_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Reindex a document by deleting its chunks and embeddings and recreating them.
    """
    from app.db.models import Document, Chunk, Embedding
    from app.embeddings.processor import process_document
    
    try:
        # Check if document exists
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            raise HTTPException(status_code=404, detail=f"Document with ID {document_id} not found")
        
        # Delete existing chunks and embeddings
        chunks = db.query(Chunk).filter(Chunk.document_id == document_id).all()
        for chunk in chunks:
            db.query(Embedding).filter(Embedding.chunk_id == chunk.id).delete()
        db.query(Chunk).filter(Chunk.document_id == document_id).delete()
        db.commit()
        
        # Reprocess document in background
        background_tasks.add_task(process_document, document_id, db)
        
        return {"message": f"Document {document_id} reindexing started"}
    
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error reindexing document {document_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error reindexing document: {str(e)}")

@router.post("/reindex-all")
async def reindex_all_documents(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Reindex all documents in the database.
    """
    from app.db.models import Document, Chunk, Embedding
    from app.embeddings.processor import process_document
    
    try:
        # Get all documents
        documents = db.query(Document).all()
        
        # Delete all chunks and embeddings
        db.query(Embedding).delete()
        db.query(Chunk).delete()
        db.commit()
        
        # Reprocess all documents in background
        for document in documents:
            background_tasks.add_task(process_document, document.id, db)
        
        return {"message": f"Reindexing started for {len(documents)} documents"}
    
    except Exception as e:
        db.rollback()
        logger.error(f"Error reindexing all documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error reindexing all documents: {str(e)}")