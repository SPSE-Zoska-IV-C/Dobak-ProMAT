# Project TODO List - Maturitný Projekt
> Internal Project Management System with AI Document Chat

## ✅ Completed Features

### Database & Schema
- [ ] SQLite schema design (`schema_sqlite.sql`)
  - [ ] Users table with roles (admin, manager, member)
  - [ ] Projects table with ownership
  - [ ] Project members with roles (manager, contributor, reader)
  - [ ] Tasks with status, priority, assignee
  - [ ] Documents with versioning and metadata
  - [ ] Chunks and embeddings tables for RAG
  - [ ] Chats and messages with citations
  - [ ] Audit logs
  - [ ] Auth tokens table
  - [ ] FTS5 virtual tables for full-text search
  - [ ] Triggers for updated_at timestamps
  - [ ] Triggers for FTS index maintenance

### Authentication & Authorization
- [ ] API keys migration script (`migrations_001_api_keys.sql`)
- [ ] In-memory ACL prototype (`acl.py`)
  - [ ] User roles hierarchy
  - [ ] Project membership roles
  - [ ] `@require_role` decorator
  - [ ] `@require_project_role` decorator
  - [ ] Demo seed data
- [ ] Database-backed ACL (`db_acl.py`)
  - [ ] API key hashing with SHA256
  - [ ] User lookup by API key
  - [ ] Role-based access control
  - [ ] Project role validation
  - [ ] Fallback mode (memory vs DB)

### Flask Application
- [ ] Basic Flask app setup (`app.py`)
- [ ] Centralized JSON error handling
- [ ] Sign-in/sign-out flow
- [ ] Dashboard view
- [ ] Project creation endpoint
- [ ] User profile endpoint (`/me`)
- [ ] Project view endpoint with ACL
- [ ] Admin metrics endpoint
- [ ] Session-based authentication
- [ ] Dual ACL mode support (memory/DB)

### Frontend Templates
- [ ] Base layout templates
- [ ] Sign-in page (`signin.html`)
- [ ] Dashboard page (`dashboard.html`)
- [ ] Index/landing page (`index.html`)
- [ ] CSS styling (`main.css`)

### RAG & AI Features
- [ ] Document chunking prototype (`prototype_chunk_embed.py`)
  - [ ] Text file ingestion
  - [ ] Sentence-based chunking
  - [ ] Embedding generation (sentence-transformers)
  - [ ] SQLite storage for chunks and embeddings
  - [ ] Hash-based fallback for offline mode
  - [ ] Semantic search with cosine similarity
- [ ] RAG chat prototype (`rag_chat_prototype.py`)
  - [ ] Semantic retrieval
  - [ ] Optional FTS hybrid search
  - [ ] Simple re-ranking
  - [ ] Citation support
  - [ ] Answer synthesis placeholder

### Documentation
- [ ] README with project description
- [ ] API design document (`API_DESIGN.md`)
  - [ ] REST API endpoint specifications
  - [ ] Data models
  - [ ] ACL migration notes

### Dependencies
- [ ] Requirements file (`requirements.txt`)
  - [ ] Flask 2.3.2
  - [ ] sentence-transformers
  - [ ] nltk

---

## 🔄 In Progress / Partially Complete

### API Endpoints
- [ ] Complete REST API implementation (only prototypes exist)
  - [ ] GET `/me` - user profile
  - [ ] GET `/projects/{id}` - project view (basic)
  - [ ] Implement full CRUD for projects
  - [ ] Implement full CRUD for tasks
  - [ ] Implement full CRUD for documents
  - [ ] Implement chat/RAG endpoints

---

## 📋 TODO - High Priority

### Core Features

#### 1. Document Management
- [ ] File upload endpoint (`POST /api/v1/projects/{project_id}/documents`)
  - [ ] Support PDF file upload
  - [ ] Support DOCX file upload
  - [ ] Extract text from PDF
  - [ ] Extract text from DOCX
  - [ ] Calculate SHA256 checksum
  - [ ] Store file metadata in database
  - [ ] Store extracted text
- [ ] Document listing endpoint
- [ ] Document download endpoint
- [ ] Document versioning support
- [ ] Document tagging system

#### 2. Task Management
- [x] Task CRUD endpoints
  - [x] Create task
  - [x] List tasks (with filters: status, assignee, priority)
  - [x] Update task
  - [x] Delete task
  - [x] Reorder tasks (kanban)
- [x] Task comments system
- [ ] Task due date notifications
- [x] Task search integration with FTS

#### 3. Project Management
- [x] Complete project CRUD
  - [x] Update project details
  - [x] Archive/restore projects
  - [x] Delete projects
- [x] Project member management UI
  - [x] Add members
  - [x] Remove members
  - [x] Change member roles
- [x] Project activity feed
- [x] Project statistics/metrics

#### 4. RAG Integration
- [ ] Integrate chunking into document upload flow
- [ ] Automatic embedding generation on upload
- [ ] Chat session management
  - [ ] Create chat session
  - [ ] List chat sessions
  - [ ] Delete chat sessions
- [ ] Message endpoints
  - [ ] Send message with RAG retrieval
  - [ ] List messages with citations
- [ ] Multi-document chat support
- [ ] Local LLM integration (Ollama)
  - [ ] Install and configure Ollama
  - [ ] Replace answer synthesis placeholder
  - [ ] Model selection (llama2, mistral, etc.)

#### 5. Search Functionality
- [ ] Hybrid search endpoint (`/api/v1/projects/{project_id}/search`)
- [ ] FTS integration for tasks
- [ ] FTS integration for documents
- [ ] Semantic search across all project documents
- [ ] Search filters (by document, date range, author)
- [ ] Search result highlighting

---

## 📋 TODO - Medium Priority

### User Experience

#### 6. Frontend UI/UX
- [x] Project detail page
  - [x] Task kanban board
  - [x] Document list
  - [x] Project members list
- [x] Task detail modal/page
- [ ] Document viewer page
- [ ] Chat interface
  - [ ] Message input
  - [ ] Message history
  - [ ] Citation display with highlights
  - [ ] Copy/export chat
- [x] User settings page
  - [x] Profile settings
  - [x] Password change
  - [x] Theme preferences
  - [x] Notification preferences
- [x] Responsive mobile layout
  - [x] Mobile navigation
  - [x] Touch-friendly interactions
  - [x] Responsive tables and forms
- [x] Dark mode support
  - [x] Theme switcher (light/dark/auto)
  - [x] Dark mode CSS variables
  - [x] System preference detection

#### 7. Security & Auth
- [ ] JWT token implementation (replace API keys)
- [ ] Token refresh mechanism
- [ ] Password reset flow
- [ ] Email verification
- [ ] Two-factor authentication (optional)
- [ ] Session timeout
- [ ] Rate limiting
- [ ] CSRF protection

#### 8. Data Management
- [ ] Database initialization script
- [ ] Seed data script for testing
- [ ] Database backup/restore utility
- [ ] Migration system (alembic or custom)
- [ ] Data export functionality
- [ ] Data import from CSV/JSON

---

## 📋 TODO - Low Priority / Future Enhancements

### Advanced Features

#### 9. Notifications
- [ ] In-app notification system
- [ ] Email notifications (optional)
  - [ ] Task assignments
  - [ ] Due date reminders
  - [ ] Project invitations
- [ ] Notification preferences

#### 10. Analytics & Reporting
- [ ] Project progress reports
- [ ] User activity analytics
- [ ] Document usage statistics
- [ ] RAG query analytics
- [ ] Export reports to PDF
- [ ] Dashboard charts/graphs

#### 11. Collaboration
- [ ] Real-time updates (WebSocket)
- [ ] Collaborative editing indicators
- [ ] @mentions in comments
- [ ] Activity timeline per project
- [ ] User presence indicators

#### 12. Advanced RAG Features
- [ ] Document summarization
- [ ] Key point extraction
- [ ] Multi-language support
- [ ] Custom prompt templates
- [ ] Fine-tune embeddings for domain
- [ ] RAG result caching
- [ ] Conversation memory/context

#### 13. Integrations
- [ ] Calendar integration
- [ ] Git repository linking
- [ ] Webhook system
- [ ] REST API documentation (Swagger/OpenAPI)
- [ ] API rate limiting
- [ ] API versioning

---

## 🔧 Technical Improvements

### Code Quality
- [ ] Add unit tests
  - [ ] ACL tests
  - [ ] API endpoint tests
  - [ ] RAG functionality tests
- [ ] Add integration tests
- [ ] Code documentation (docstrings)
- [ ] Type hints throughout codebase
- [ ] Linting setup (pylint/flake8)
- [ ] Code formatting (black)
- [ ] Pre-commit hooks

### Performance
- [ ] Database indexing optimization
- [ ] Query performance profiling
- [ ] Caching layer (Redis)
- [ ] Batch embedding generation
- [ ] Async/await for I/O operations
- [ ] Connection pooling

### Deployment
- [ ] Docker containerization
- [ ] Docker Compose setup
- [ ] Environment configuration (.env)
- [ ] Production WSGI server (Gunicorn)
- [ ] Reverse proxy setup (nginx)
- [ ] SSL/TLS configuration
- [ ] Logging configuration
- [ ] Error monitoring (Sentry)
- [ ] Health check endpoints

### Documentation
- [ ] User manual
- [ ] Admin guide
- [ ] API documentation
- [ ] Architecture diagram
- [ ] Database ER diagram
- [ ] Setup/installation guide
- [ ] Contribution guidelines

---

## 🐛 Known Issues / Bugs

- [ ] Error handling incomplete in several endpoints
- [ ] No input validation in project creation
- [ ] Dashboard user lookup workaround (ACL mode)
- [ ] No pagination in project list
- [ ] Missing file size limits for uploads
- [ ] No cleanup of orphaned files
- [ ] Session security needs hardening

---

## 📝 Notes

### Dependencies to Add
- [ ] PyPDF2 or pypdf for PDF parsing
- [ ] python-docx for DOCX parsing
- [ ] requests (for Ollama API)
- [ ] python-dotenv (environment variables)
- [ ] werkzeug (security utilities)
- [ ] pytest (testing)

### Configuration Needed
- [ ] Environment variables documentation
- [ ] Default admin user creation
- [ ] Ollama model selection
- [ ] File upload directory
- [ ] Max file size settings
- [ ] Embedding model selection

---

## 🎯 Maturitná Práca Milestones

### MVP (Minimum Viable Product)
- [ ] Complete document upload with PDF support
- [ ] Basic task management
- [ ] Working RAG chat with local LLM
- [ ] User authentication
- [ ] Basic UI for all features

### Demo Ready
- [ ] Polish UI/UX
- [ ] Add sample data
- [ ] Prepare presentation slides
- [ ] Record demo video
- [ ] Test all workflows

### Final Submission
- [ ] Complete documentation
- [ ] Code cleanup
- [ ] Performance testing
- [ ] Bug fixes
- [ ] Presentation preparation

---

**Last Updated:** October 19, 2025  
**Project Status:** Early Development Phase  
**Next Focus:** Document upload and RAG integration
