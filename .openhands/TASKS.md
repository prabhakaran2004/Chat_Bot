# Task List

1. 🔄 Assess repository state and scaffold project structure
Create server (FastAPI) and client (React) folders, plus Docker and config files.
2. ⏳ Implement FastAPI backend with /ask and /alerts endpoints
Include RAG pipeline hooks, CORS, and configuration.
3. ⏳ Implement data source connectors (FDA, PubMed, Drugs.com, WHO)
HTTP clients, parsing, and safety alerts via openFDA enforcement.
4. ⏳ Implement RAG pipeline and OpenAI integration
Aggregate retrieved content, prompt build for Patient/Doctor modes, multilingual support.
5. ⏳ Add database models and logging (PostgreSQL with SQLite fallback)
SQLAlchemy models for QueryLog, Source citations; auto-create tables.
6. ⏳ Build React frontend chat UI with mode toggle, language selector, voice I/O, PDF export
Vite-based minimal app, show citations, call backend.
7. ⏳ Dockerize services and add docker-compose with Postgres
Server, client, and Postgres services with proper ports and CORS.
8. ⏳ Run services locally to validate basic E2E
Start backend on 12001 and frontend on 12000.
9. ⏳ Provide architecture diagram, sample Q&A, and deployment instructions
Deliverables in conversation response.

