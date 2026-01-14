# 🚀 Smart Comments App

> Full-stack blog application with AI-powered comment moderation using Django REST Framework and React TypeScript.

[![Tests](https://img.shields.io/badge/tests-33%20passed-brightgreen)](.) 
[![Coverage](https://img.shields.io/badge/coverage-88%25-brightgreen)](.)
[![Python](https://img.shields.io/badge/python-3.11-blue)](.)
[![React](https://img.shields.io/badge/react-18-blue)](.)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [AI Classification](#ai-classification)
- [Testing](#testing)
- [Deployment](#deployment)
- [API Documentation](#api-documentation)

---

## 🎯 Overview

Smart Comments is a production-ready blog platform with intelligent comment moderation. Comments are automatically analyzed using AI to detect inappropriate content and flag them for moderator review.

### Key Features

✅ **Blog Post Management** - Create and view blog posts  
✅ **Smart Comments** - Users can comment on posts with real-time validation  
✅ **AI-Powered Moderation** - Automatic classification of comments (safe/needs review)  
✅ **Moderator Dashboard** - Review and manage flagged comments  
✅ **Real-time Feedback** - Visual indicators for content status  
✅ **Production-Ready** - Docker, CI/CD, comprehensive tests, 88% code coverage  

---

## 🛠️ Tech Stack

### Backend
- **Django** - Web framework
- **Django REST Framework** - API development
- **PostgreSQL** - Production database
- **SQLite** - Development/testing
- **drf-spectacular** - OpenAPI/Swagger documentation
- **pytest** - Testing framework

### Frontend
- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool
- **TailwindCSS** - Styling
- **React Router** - Navigation
- **React Hot Toast** - Notifications

### DevOps
- **Docker & Docker Compose** - Containerization
- **Nginx** - Production web server

---

## ⚡ Quick Start

### Option 1: Docker (Recommended) - 5 minutes

```bash
# Clone the repository
git clone <repository-url>
cd smart-comments-app

# Start everything with one command
./start-docker.sh

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/api/docs/
```

### Option 2: Local Development - 10 minutes

**Prerequisites:**
- Python 3.11+
- Node.js 20+
- PostgreSQL 15+

```bash
# Quick setup script
./start-local.sh
or
./start-local.bat #if you are a windows user

# Or manual setup:

# 1. Backend Setup
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements/base.txt

# Create database
createdb smart_comments

# Configure environment
cp .env.example .env
# Edit .env with your database credentials

# Run migrations
python manage.py migrate
python manage.py createcachetable

# Create sample data (optional)
python init_sample_data.py

# Start backend
python manage.py runserver

# 2. Frontend Setup (new terminal)
cd frontend
npm install
npm run dev

# Access: http://localhost:5173
```

---

## 🏗️ Architecture

### System Design

```
┌─────────────────┐      ┌──────────────────┐      ┌─────────────────┐
│                 │      │                  │      │                 │
│  React Frontend │◄────►│  Django Backend  │◄────►│   PostgreSQL    │
│  (TypeScript)   │      │  (REST API)      │      │   Database      │
│                 │      │                  │      │                 │
└─────────────────┘      └──────────────────┘      └─────────────────┘
                                 │
                                 ▼
                         ┌───────────────┐
                         │ Classification│
                         │   Service     │
                         │  (AI/ML)      │
                         └───────────────┘
```

### Backend Architecture (Django)

**Service-Oriented Architecture:**
- **Models** - Database schema (`Post`, `Comment`)
- **Serializers** - Data validation and transformation
- **Services** - Business logic (comment creation, classification)
- **Views** - API endpoints (REST)

**Why this architecture?**
- ✅ Separation of concerns
- ✅ Easy to test
- ✅ Maintainable and scalable
- ✅ Can extract into microservices later

### Frontend Architecture (React)

**Component-Based:**
- **Pages** - Route-level components (PostList, PostDetail, Moderator)
- **Components** - Reusable UI (PostCard, CommentList, CommentForm)
- **Services** - API integration layer
- **Types** - TypeScript interfaces

### Database Schema

```sql
-- Posts Table
CREATE TABLE blog_posts (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    body TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Comments Table
CREATE TABLE blog_comments (
    id SERIAL PRIMARY KEY,
    text TEXT NOT NULL,
    author VARCHAR(100) NOT NULL,
    post_id INTEGER REFERENCES blog_posts(id),
    created_at TIMESTAMP DEFAULT NOW(),
    flagged BOOLEAN DEFAULT FALSE,
    classification_result VARCHAR(20),
    classification_confidence DECIMAL(5,4)
);
```

---

## 🤖 AI Classification

The app uses a flexible multi-strategy classification system:

### 1. Rule-Based Classifier (Default) ⚡

**Fast, reliable, no dependencies required.**

```python
# Detects:
- Spam keywords (buy, click, urgent, limited offer)
- Toxic language (hate, stupid, terrible)
- Harassment patterns
- Excessive caps (SHOUTING)
- Excessive punctuation (!!!)
- Very short comments
```

**Pros:**
- ⚡ Ultra-fast (< 1ms)
- 💰 Free
- 🔒 Complete privacy
- 📊 Predictable

**Cons:**
- 🎯 70-80% accuracy
- 🛠️ Manual updates needed

### 2. OpenAI API (Optional) ⭐ **Recommended for Production**

**Industry-leading accuracy with OpenAI's Moderation API.**

```python
# Detects:
✅ Hate speech
✅ Harassment & bullying
✅ Self-harm content
✅ Sexual content
✅ Violence & threats
✅ Spam & scams
```

**Pros:**
- 🎯 **95%+ accuracy**
- 🌍 **100+ languages**
- ⚡ **50-100ms response time**
- 🔄 **Constantly improving**
- 📊 **Detailed confidence scores**

**Cons:**
- 💰 API costs (~$0.0004 per 1K tokens, very cheap)
- 🌐 Requires internet
- 🔒 Data sent to OpenAI

**Cost Example:**
- 1,000 comments/month: ~$0.02 (2 cents!)
- 1 million comments: ~$20

### How to Enable OpenAI Classification

```bash
# 1. Get API key from https://platform.openai.com/api-keys

# 2. Install OpenAI library
cd backend
pip install openai>=1.0.0

# 3. Configure environment variables
# Edit backend/.env:
COMMENT_CLASSIFICATION_METHOD=ml_openai
OPENAI_API_KEY=sk-your-actual-key-here

# 4. Restart server
./start-local.sh
```

### 3. HuggingFace Transformers (Optional)

**Self-hosted ML model for complete privacy.**

```bash
# Install
pip install transformers>=4.30.0 torch>=2.0.0

# Configure
COMMENT_CLASSIFICATION_METHOD=ml_huggingface
```

**Pros:**
- 🎯 85-90% accuracy
- 🔒 Complete privacy (self-hosted)
- 💰 Free

**Cons:**
- 🐌 Slower (100-500ms)
- 💾 Large model download (~500MB)
- 🖥️ Higher memory usage

### Classification Strategy

The system automatically falls back to rule-based if:
- Selected method fails
- API key is invalid/missing
- Network unavailable
- Library not installed

**Your app never crashes due to classification errors!**

---

## 🧪 Testing

### Run Tests

```bash
cd backend
source venv/bin/activate

# Run all tests
python -m pytest apps/blog/tests/ -v

# Run with coverage
python -m pytest apps/blog/tests/ --cov=apps --cov-report=html

# Run specific test file
python -m pytest apps/blog/tests/test_services.py -v

# In Docker
docker-compose exec backend pytest apps/blog/tests/ -v
```

### Test Results

```
============================== 33 passed in 0.44s ==============================
Required test coverage of 60% reached. Total coverage: 88.01%
```

**Test Coverage:**
- ✅ Models: 100%
- ✅ Services: 100%
- ✅ Views: 91%
- ✅ Serializers: 100%
- ✅ Overall: 88%

### What's Tested

- ✅ Blog post CRUD operations
- ✅ Comment creation and listing
- ✅ AI classification (all methods)
- ✅ Comment flagging logic
- ✅ API endpoints and responses
- ✅ Data validation
- ✅ Error handling

---

## 🚀 Deployment

### Docker Production Deployment

```bash
# Build and start
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

### Environment Variables

```bash
# Backend (.env)
DEBUG=False
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DB_NAME=smart_comments
DB_USER=postgres
DB_PASSWORD=your-db-password
DB_HOST=db
DB_PORT=5432
COMMENT_CLASSIFICATION_METHOD=ml_openai
OPENAI_API_KEY=sk-your-key-here

# Frontend (.env)
VITE_API_BASE_URL=https://api.yourdomain.com/api/v1
```

### CI/CD with GitHub Actions

Automated pipeline included:
- ✅ Linting (Black, Flake8, ESLint)
- ✅ Type checking (mypy, TypeScript)
- ✅ Unit & integration tests
- ✅ Code coverage reporting
- ✅ Docker image building
- ✅ Deployment (optional)

### Production Checklist

- [ ] Set `DEBUG=False`
- [ ] Change `SECRET_KEY`
- [ ] Configure `ALLOWED_HOSTS`
- [ ] Use PostgreSQL (not SQLite)
- [ ] Set up HTTPS/SSL
- [ ] Configure CORS properly
- [ ] Enable rate limiting
- [ ] Set up logging/monitoring
- [ ] Configure backups
- [ ] Enable OpenAI classification (optional)

---

## 📚 API Documentation

### Interactive API Docs

- **Swagger UI:** http://localhost:8000/api/docs/
- **ReDoc:** http://localhost:8000/api/redoc/
- **OpenAPI Schema:** http://localhost:8000/api/schema/

### Key Endpoints

```http
# Posts
GET    /api/v1/blog/posts/          # List all posts
GET    /api/v1/blog/posts/{id}/     # Get post with comments

# Comments
POST   /api/v1/blog/comments/create/  # Create comment (auto-classified)
GET    /api/v1/blog/comments/          # List comments
GET    /api/v1/blog/comments/?flagged=true  # List flagged only
GET    /api/v1/blog/comments/?post_id=1     # Filter by post
```

### Example: Create Comment

```bash
curl -X POST http://localhost:8000/api/v1/blog/comments/create/ \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Great article, thanks for sharing!",
    "author": "John Doe",
    "post": 1
  }'
```

**Response:**
```json
{
  "id": 1,
  "text": "Great article, thanks for sharing!",
  "author": "John Doe",
  "post": 1,
  "created_at": "2026-01-14T00:00:00Z",
  "flagged": false,
  "classification_result": "safe",
  "classification_confidence": 0.95
}
```

---

## 📁 Project Structure

```
smart-comments-app/
├── backend/                    # Django backend
│   ├── apps/
│   │   └── blog/              # Blog app
│   │       ├── models.py      # Post, Comment models
│   │       ├── serializers.py # DRF serializers
│   │       ├── views.py       # API views
│   │       ├── services/      # Business logic
│   │       │   ├── comment_service.py
│   │       │   └── classification_service.py
│   │       └── tests/         # 33 tests, 88% coverage
│   ├── main/
│   │   ├── settings/          # Django settings
│   │   │   ├── base.py
│   │   │   ├── dev.py
│   │   │   ├── prod.py
│   │   │   └── test.py
│   │   └── urls.py
│   ├── requirements/
│   │   └── base.txt
│   ├── manage.py
│   ├── pytest.ini
│   └── .env.example
├── frontend/                   # React frontend
│   ├── src/
│   │   ├── components/
│   │   │   ├── blog/          # Post, Comment components
│   │   │   ├── layout/        # Header, Footer
│   │   │   └── ui/            # Reusable UI components
│   │   ├── pages/
│   │   │   ├── PostList.tsx
│   │   │   ├── PostDetail.tsx
│   │   │   └── Moderator.tsx
│   │   ├── services/
│   │   │   └── api.ts         # API client
│   │   ├── types/
│   │   │   └── blog.ts        # TypeScript types
│   │   └── main.tsx
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── docker-compose.yml          # Production Docker setup
├── docker-compose.dev.yml      # Development Docker setup
├── start-docker.sh             # Quick Docker startup
├── start-local.sh              # Quick local startup
├── Makefile                    # Useful commands
└── README.md                   # This file
```

---

## 🔧 Development

### Useful Commands

```bash
# Backend
make backend-shell          # Django shell
make backend-migrations     # Create migrations
make backend-migrate        # Apply migrations
make backend-test          # Run tests
make backend-lint          # Lint code

# Frontend
make frontend-dev          # Start dev server
make frontend-build        # Build for production
make frontend-lint         # Lint code

# Docker
make docker-up             # Start containers
make docker-down           # Stop containers
make docker-logs           # View logs
make docker-shell          # Backend shell
```

### Code Style

**Backend:**
- Black (formatter)
- Flake8 (linter)
- isort (import sorting)

**Frontend:**
- ESLint
- Prettier (via ESLint)
- TypeScript strict mode
