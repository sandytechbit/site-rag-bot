import requests
import logging
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from typing import List, Set, Dict, Any, Optional
import xml.etree.ElementTree as ET
import re
from app.core.config import settings
from io import BytesIO
from pdfminer.high_level import extract_text

logger = logging.getLogger(__name__)

class Crawler:
    def __init__(self):
        self.visited_urls: Set[str] = set()
        self.max_depth = settings.MAX_CRAWL_DEPTH
        self.max_pages = settings.MAX_PAGES_PER_SITE
        self.headers = {
            "User-Agent": settings.USER_AGENT
        }
    
    def is_valid_url(self, url: str, base_url: str) -> bool:
        """Check if URL is valid and belongs to the same domain."""
        parsed_url = urlparse(url)
        parsed_base = urlparse(base_url)
        
        # Check if URL is absolute and has the same domain
        if parsed_url.netloc and parsed_url.netloc != parsed_base.netloc:
            return False
        
        # Skip URLs with fragments or query parameters
        if parsed_url.fragment:
            return False
        
        # Skip common non-content file types
        if re.search(r'\.(css|js|jpg|jpeg|png|gif|svg|ico|woff|woff2|ttf|eot)$', parsed_url.path):
            return False
        
        return True
    
    def extract_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract all links from a BeautifulSoup object."""
        links = []
        for link in soup.find_all('a', href=True):
            href = link['href']
            full_url = urljoin(base_url, href)
            if self.is_valid_url(full_url, base_url):
                links.append(full_url)
        return links
    
    def extract_content(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract title and content from a BeautifulSoup object."""
        # Extract title
        title = soup.title.string if soup.title else ""
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.extract()
        
        # Extract text content
        content = soup.get_text(separator="\n", strip=True)
        
        return {
            "title": title,
            "content": content
        }
    
    def extract_pdf_content(self, pdf_content: bytes) -> str:
        """Extract text from PDF content."""
        try:
            pdf_file = BytesIO(pdf_content)
            text = extract_text(pdf_file)
            return text
        except Exception as e:
            logger.error(f"Error extracting PDF content: {str(e)}")
            return ""
    
    def crawl_url(self, url: str, depth: int = 0) -> Optional[Dict[str, Any]]:
        """Crawl a single URL and return its content."""
        if url in self.visited_urls:
            return None
        
        if depth > self.max_depth or len(self.visited_urls) >= self.max_pages:
            return None
        
        self.visited_urls.add(url)
        logger.info(f"Crawling URL: {url} (depth: {depth})")
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            content_type = response.headers.get('Content-Type', '')
            
            # Handle HTML content
            if 'text/html' in content_type:
                soup = BeautifulSoup(response.content, 'html.parser')
                extracted_content = self.extract_content(soup)
                
                return {
                    "url": url,
                    "title": extracted_content["title"],
                    "content": extracted_content["content"],
                    "content_type": "html",
                    "links": self.extract_links(soup, url),
                    "source": "crawled"
                }
            
            # Handle PDF content
            elif 'application/pdf' in content_type:
                pdf_text = self.extract_pdf_content(response.content)
                return {
                    "url": url,
                    "title": url.split('/')[-1],
                    "content": pdf_text,
                    "content_type": "pdf",
                    "links": [],
                    "source": "crawled"
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error crawling URL {url}: {str(e)}")
            return None
    
    def crawl_site(self, base_url: str) -> List[Dict[str, Any]]:
        """Crawl a website starting from the base URL."""
        self.visited_urls = set()
        pages_to_crawl = [(base_url, 0)]  # (url, depth)
        crawled_pages = []
        
        while pages_to_crawl and len(self.visited_urls) < self.max_pages:
            url, depth = pages_to_crawl.pop(0)
            
            page_data = self.crawl_url(url, depth)
            if page_data:
                crawled_pages.append(page_data)
                
                # Add links to crawl queue if within depth limit
                if depth < self.max_depth:
                    for link in page_data.get("links", []):
                        if link not in self.visited_urls:
                            pages_to_crawl.append((link, depth + 1))
        
        logger.info(f"Crawled {len(crawled_pages)} pages from {base_url}")
        return crawled_pages
    
    def parse_sitemap(self, sitemap_url: str) -> List[str]:
        """Parse a sitemap XML and return a list of URLs."""
        try:
            response = requests.get(sitemap_url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            urls = []
            root = ET.fromstring(response.content)
            
            # Handle standard sitemaps
            for url in root.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}url'):
                loc = url.find('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')
                if loc is not None and loc.text:
                    urls.append(loc.text)
            
            # Handle sitemap index files
            for sitemap in root.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}sitemap'):
                loc = sitemap.find('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')
                if loc is not None and loc.text:
                    # Recursively parse nested sitemaps
                    nested_urls = self.parse_sitemap(loc.text)
                    urls.extend(nested_urls)
            
            return urls
            
        except Exception as e:
            logger.error(f"Error parsing sitemap {sitemap_url}: {str(e)}")
            return []
    
    def crawl_from_sitemap(self, sitemap_url: str) -> List[Dict[str, Any]]:
        """Crawl a website using its sitemap."""
        urls = self.parse_sitemap(sitemap_url)
        logger.info(f"Found {len(urls)} URLs in sitemap {sitemap_url}")
        
        crawled_pages = []
        for url in urls[:self.max_pages]:
            page_data = self.crawl_url(url)
            if page_data:
                crawled_pages.append(page_data)
        
        return crawled_pages