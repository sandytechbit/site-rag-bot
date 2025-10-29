import logging
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.db.models import Embedding, Chunk, Document
from app.core.config import settings
import openai
import numpy as np

logger = logging.getLogger(__name__)

# Configure OpenAI API key
openai.api_key = settings.OPENAI_API_KEY

class VectorStore:
    def __init__(self, db: Session):
        self.db = db
        self.embedding_dimension = settings.EMBEDDING_DIMENSION
    
    def create_embedding(self, text: str) -> List[float]:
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
    
    def similarity_search(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar chunks using pgvector's cosine similarity.
        Returns top k chunks with their similarity scores and document info.
        """
        try:
            # Create embedding for query
            query_embedding = self.create_embedding(query)
            
            # Convert to numpy array for pgvector
            embedding_array = np.array(query_embedding)
            
            # Use pgvector's cosine similarity search
            sql = text("""
                SELECT 
                    c.id AS chunk_id,
                    c.content AS chunk_content,
                    d.id AS document_id,
                    d.title AS document_title,
                    d.url AS document_url,
                    1 - (e.embedding <=> :embedding) AS similarity
                FROM 
                    embeddings e
                JOIN 
                    chunks c ON e.chunk_id = c.id
                JOIN 
                    documents d ON c.document_id = d.id
                ORDER BY 
                    e.embedding <=> :embedding
                LIMIT :k
            """)
            
            result = self.db.execute(
                sql, 
                {"embedding": embedding_array.tolist(), "k": k}
            )
            
            # Format results
            results = []
            for row in result:
                results.append({
                    "chunk_id": row.chunk_id,
                    "content": row.chunk_content,
                    "document_id": row.document_id,
                    "document_title": row.document_title,
                    "document_url": row.document_url,
                    "similarity": float(row.similarity)
                })
            
            return results
        
        except Exception as e:
            logger.error(f"Error in similarity search: {str(e)}")
            raise
    
    def is_query_in_domain(self, query: str, threshold: float = 0.7) -> bool:
        """
        Check if a query is in the domain of the knowledge base.
        Returns True if the query is similar enough to any document in the database.
        """
        try:
            # Get top result
            results = self.similarity_search(query, k=1)
            
            # If no results or similarity below threshold, query is out of domain
            if not results or results[0]["similarity"] < threshold:
                return False
            
            return True
        
        except Exception as e:
            logger.error(f"Error checking if query is in domain: {str(e)}")
            # Default to True to avoid false negatives
            return True