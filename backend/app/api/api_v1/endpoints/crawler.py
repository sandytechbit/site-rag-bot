from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, HttpUrl
from app.db.base import get_db
from app.crawler.crawler import Crawler
from app.db.models import Document
from app.embeddings.processor import process_document
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

class CrawlRequest(BaseModel):
    url: HttpUrl
    max_depth: Optional[int] = None
    max_pages: Optional[int] = None

class SitemapRequest(BaseModel):
    sitemap_url: HttpUrl

class DocumentResponse(BaseModel):
    id: int
    url: str
    title: str
    content_type: str
    source: str

    class Config:
        orm_mode = True

@router.post("/crawl", response_model=List[DocumentResponse])
async def crawl_site(
    request: CrawlRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Crawl a website and store its content in the database.
    """
    crawler = Crawler()
    if request.max_depth is not None:
        crawler.max_depth = request.max_depth
    if request.max_pages is not None:
        crawler.max_pages = request.max_pages
    
    try:
        crawled_pages = crawler.crawl_site(str(request.url))
        
        # Store documents in database
        documents = []
        for page in crawled_pages:
            doc = Document(
                url=page["url"],
                title=page["title"],
                content=page["content"],
                content_type=page["content_type"],
                source=page["source"]
            )
            db.add(doc)
            db.flush()  # Get the ID without committing
            documents.append(doc)
            
            # Process document in background (chunking and embedding)
            background_tasks.add_task(process_document, doc.id, db)
        
        db.commit()
        return documents
    
    except Exception as e:
        db.rollback()
        logger.error(f"Error crawling site: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error crawling site: {str(e)}")

@router.post("/sitemap", response_model=List[DocumentResponse])
async def crawl_sitemap(
    request: SitemapRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Crawl a website using its sitemap and store its content in the database.
    """
    crawler = Crawler()
    
    try:
        crawled_pages = crawler.crawl_from_sitemap(str(request.sitemap_url))
        
        # Store documents in database
        documents = []
        for page in crawled_pages:
            doc = Document(
                url=page["url"],
                title=page["title"],
                content=page["content"],
                content_type=page["content_type"],
                source=page["source"]
            )
            db.add(doc)
            db.flush()  # Get the ID without committing
            documents.append(doc)
            
            # Process document in background (chunking and embedding)
            background_tasks.add_task(process_document, doc.id, db)
        
        db.commit()
        return documents
    
    except Exception as e:
        db.rollback()
        logger.error(f"Error crawling sitemap: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error crawling sitemap: {str(e)}")

@router.post("/upload-pdf", response_model=DocumentResponse)
async def upload_pdf(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db)
):
    """
    Upload a PDF file and store its content in the database.
    """
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    try:
        content = await file.read()
        
        # Extract text from PDF
        crawler = Crawler()
        pdf_text = crawler.extract_pdf_content(content)
        
        # Store document in database
        doc = Document(
            url=file.filename,  # Use filename as URL for uploaded files
            title=file.filename,
            content=pdf_text,
            content_type="pdf",
            source="uploaded"
        )
        db.add(doc)
        db.flush()
        
        # Process document in background (chunking and embedding)
        if background_tasks:
            background_tasks.add_task(process_document, doc.id, db)
        
        db.commit()
        return doc
    
    except Exception as e:
        db.rollback()
        logger.error(f"Error processing PDF: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")