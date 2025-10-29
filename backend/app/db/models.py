from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean, Float
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
from app.db.base import Base

class Document(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, index=True)
    title = Column(String)
    content = Column(Text)
    content_type = Column(String)  # html, pdf, etc.
    source = Column(String)  # crawled, uploaded, etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    chunks = relationship("Chunk", back_populates="document", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Document(id={self.id}, url='{self.url}', title='{self.title}')>"

class Chunk(Base):
    __tablename__ = "chunks"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"))
    content = Column(Text)
    chunk_index = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    document = relationship("Document", back_populates="chunks")
    embedding = relationship("Embedding", back_populates="chunk", uselist=False, cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Chunk(id={self.id}, document_id={self.document_id}, chunk_index={self.chunk_index})>"

class Embedding(Base):
    __tablename__ = "embeddings"
    
    id = Column(Integer, primary_key=True, index=True)
    chunk_id = Column(Integer, ForeignKey("chunks.id"), unique=True)
    embedding = Column(Vector(1536))  # OpenAI embedding dimension
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    chunk = relationship("Chunk", back_populates="embedding")
    
    def __repr__(self):
        return f"<Embedding(id={self.id}, chunk_id={self.chunk_id})>"

class QueryLog(Base):
    __tablename__ = "query_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    query = Column(Text)
    response = Column(Text)
    sources = Column(ARRAY(Integer))  # Array of chunk IDs
    feedback = Column(Boolean, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<QueryLog(id={self.id}, query='{self.query[:20]}...', created_at='{self.created_at}')>"

class EvaluationSet(Base):
    __tablename__ = "evaluation_sets"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    questions = relationship("EvaluationQuestion", back_populates="evaluation_set", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<EvaluationSet(id={self.id}, name='{self.name}')>"

class EvaluationQuestion(Base):
    __tablename__ = "evaluation_questions"
    
    id = Column(Integer, primary_key=True, index=True)
    evaluation_set_id = Column(Integer, ForeignKey("evaluation_sets.id"))
    question = Column(Text)
    expected_answer = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    evaluation_set = relationship("EvaluationSet", back_populates="questions")
    results = relationship("EvaluationResult", back_populates="question", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<EvaluationQuestion(id={self.id}, question='{self.question[:20]}...')>"

class EvaluationResult(Base):
    __tablename__ = "evaluation_results"
    
    id = Column(Integer, primary_key=True, index=True)
    question_id = Column(Integer, ForeignKey("evaluation_questions.id"))
    actual_answer = Column(Text)
    exact_match = Column(Boolean)
    semantic_score = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    question = relationship("EvaluationQuestion", back_populates="results")
    
    def __repr__(self):
        return f"<EvaluationResult(id={self.id}, question_id={self.question_id}, exact_match={self.exact_match})>"