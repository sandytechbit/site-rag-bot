# Site RAG Bot

A Retrieval-Augmented Generation (RAG) bot for websites with document crawling, embedding, and retrieval capabilities.

## Features

- Website crawler with sitemap/PDF ingestion
- Document chunking and embedding using pgvector/FAISS
- Top-k retrieval with guardrails (source citations, no out-of-domain answers)
- Paste-to-embed widget for Next.js
- Admin panel for uploads, reindexing, and usage analytics
- Evaluation system with exact-match/semantic QA

## Tech Stack

- Frontend: Next.js
- Backend: FastAPI
- Vector Database: PostgreSQL with pgvector / FAISS
- LLM: OpenAI / Amazon Bedrock
- Deployment: Docker, Vercel

## Project Structure

```
site-rag-bot/
├── backend/               # FastAPI backend
│   ├── app/               # Application code
│   │   ├── api/           # API endpoints
│   │   ├── core/          # Core functionality
│   │   ├── crawler/       # Web crawler and ingestion
│   │   ├── db/            # Database models and connections
│   │   ├── embeddings/    # Embedding generation
│   │   ├── retrieval/     # Vector retrieval system
│   │   └── utils/         # Utility functions
│   ├── tests/             # Backend tests
│   └── Dockerfile         # Backend Dockerfile
├── frontend/              # Next.js frontend
│   ├── app/               # Next.js app directory
│   ├── components/        # React components
│   │   ├── admin/         # Admin panel components
│   │   ├── chat/          # Chat interface components
│   │   └── widget/        # Embeddable widget components
│   ├── public/            # Static assets
│   ├── styles/            # CSS styles
│   ├── tests/             # Frontend tests
│   └── Dockerfile         # Frontend Dockerfile
├── docker-compose.yml     # Docker Compose configuration
├── .env.example           # Example environment variables
└── README.md              # Project documentation
```

## Getting Started

1. Clone the repository
2. Copy `.env.example` to `.env` and fill in the required values
3. Run `docker-compose up` to start the development environment
4. Access the frontend at http://localhost:3000
5. Access the API at http://localhost:8000

## Development

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```