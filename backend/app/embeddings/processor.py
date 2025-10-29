import logging
from typing import List, Optional
from sqlalchemy.orm import Session
from app.db.models import Document, Chunk, Embedding
from app.core.config import settings
import openai
import numpy as np
from langchain.text_splitter import RecursiveCharacterTextSplitter

logger = logging.getLogger(__name__)

# Configure OpenAI API key
openai.api_key = settings.OPENAI_API_KEY

def chunk_text(text: str) -> List[str]:
    """Split text into chunks using LangChain's RecursiveCharacterTextSplitter."""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        length_function=len,
    )
    chunks = text_splitter.split_text(text)
    return chunks

def create_embedding(text: str) -> List[float]:
    """Create an embedding for a text using OpenAI's API."""
    try:
        response = openai.Embedding.create(
            input=text,
            model="text-embedding-ada-002"
        )
        embedding = response['data'][0]['embedding']
        return embedding
    except Exception as e:
        logger.error(f"Error creating embedding: {str(e)}")
        raise

def process_document(document_id: int, db: Session) -> None:
    """Process a document by chunking it and creating embeddings."""
    try:
        # Get document from database
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            logger.error(f"Document with ID {document_id} not found")
            return
        
        # Skip if document has no content
        if not document.content:
            logger.warning(f"Document with ID {document_id} has no content")
            return
        
        # Chunk the document
        chunks = chunk_text(document.content)
        logger.info(f"Created {len(chunks)} chunks for document {document_id}")
        
        # Create chunks and embeddings
        for i, chunk_text in enumerate(chunks):
            # Create chunk
            chunk = Chunk(
                document_id=document.id,
                content=chunk_text,
                chunk_index=i
            )
            db.add(chunk)
            db.flush()  # Get the ID without committing
            
            # Create embedding
            embedding_vector = create_embedding(chunk_text)
            embedding = Embedding(
                chunk_id=chunk.id,
                embedding=embedding_vector
            )
            db.add(embedding)
        
        db.commit()
        logger.info(f"Successfully processed document {document_id}")
    
    except Exception as e:
        db.rollback()
        logger.error(f"Error processing document {document_id}: {str(e)}")
        raise

def process_text(text: str, db: Session) -> List[int]:
    """Process a text directly (for paste-to-embed feature)."""
    try:
        # Create a temporary document
        document = Document(
            url="paste-to-embed",
            title="User Input",
            content=text,
            content_type="text",
            source="user_input"
        )
        db.add(document)
        db.flush()
        
        # Process the document
        process_document(document.id, db)
        
        # Return the chunk IDs
        chunks = db.query(Chunk).filter(Chunk.document_id == document.id).all()
        chunk_ids = [chunk.id for chunk in chunks]
        
        return chunk_ids
    
    except Exception as e:
        db.rollback()
        logger.error(f"Error processing text: {str(e)}")
        raise