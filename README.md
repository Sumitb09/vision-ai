# 🚀 Vision AI Assistant

> An enterprise-grade multimodal AI platform that combines **Computer Vision, OCR, Face Authentication, Document Intelligence, Vector Search, and Large Language Models** into a unified intelligent assistant.

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-blue?style=for-the-badge&logo=python" />
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi" />
  <img src="https://img.shields.io/badge/Next.js-15-black?style=for-the-badge&logo=next.js" />
  <img src="https://img.shields.io/badge/PostgreSQL-pgvector-336791?style=for-the-badge&logo=postgresql" />
  <img src="https://img.shields.io/badge/Gemini-2.5-blueviolet?style=for-the-badge&logo=google" />
  <img src="https://img.shields.io/badge/PaddleOCR-OCR-success?style=for-the-badge" />
</p>

---

## 📖 Overview

Vision AI Assistant is a production-ready multimodal AI system capable of understanding images, scanned documents, screenshots, charts, and natural language.

It integrates modern AI models with scalable backend architecture to provide intelligent document understanding, semantic search, OCR, face authentication, and conversational AI.

---

# ✨ Features

## 🤖 AI Image Understanding

- Image Captioning
- Scene Understanding
- Object Detection
- Activity Recognition
- Visual Reasoning
- Confidence Scoring

Powered by **Google Gemini 2.5 Flash**

---

## 📄 OCR Engine

Extract structured information from:

- Receipts
- Invoices
- Books
- PDFs
- Screenshots
- Documents
- Business Cards

Output includes:

- Paragraphs
- Headings
- Lines
- Numbers
- Tables
- Plain Text

Powered by **PaddleOCR**

---

## 📑 Intelligent Document Analysis

Automatically understands uploaded documents.

Capabilities:

- Document Summarization
- Entity Extraction
- Structured JSON
- Semantic Embeddings
- Future-ready RAG Pipeline

---

## 😀 Face Authentication

Secure authentication using facial recognition.

Supports:

- Face Registration
- Face Login
- Face Embeddings
- Vector Matching
- JWT Authentication

Powered by:

- InsightFace
- pgvector

---

## 🔍 Semantic Search

Every processed document can be embedded into vector space.

Enables:

- Natural Language Search
- Similarity Search
- AI Chat with Documents
- Future RAG Applications

---

## ⚡ Modern Frontend

Built using

- Next.js 15
- React 19
- TypeScript
- TailwindCSS
- shadcn/ui
- Framer Motion
- Zustand
- TanStack Query

Features

- Responsive Dashboard
- Drag & Drop Upload
- OCR Viewer
- AI Image Viewer
- Face Authentication
- Dark Mode
- Modern UI

---

# 🏗️ Architecture

```
                    +------------------+
                    |   Next.js UI     |
                    +--------+---------+
                             |
                             |
                      REST API (JWT)
                             |
                             |
+------------------------------------------------------+
|                   FastAPI Backend                    |
|------------------------------------------------------|
|                                                      |
|  Face Auth       OCR        Image AI       Documents |
|                                                      |
| InsightFace   PaddleOCR   Gemini 2.5    Document AI  |
|                                                      |
+------------------------+-----------------------------+
                         |
                  PostgreSQL + pgvector
                         |
                  Semantic Embeddings
```

---

# 🛠️ Tech Stack

## Backend

- FastAPI
- SQLAlchemy
- PostgreSQL
- pgvector
- Redis
- Alembic
- JWT Authentication
- Pydantic v2
- OpenTelemetry

---

## AI

- Gemini 2.5 Flash
- PaddleOCR
- InsightFace
- OpenCV
- NumPy

---

## Frontend

- Next.js 15
- React 19
- TypeScript
- TailwindCSS
- shadcn/ui
- Zustand
- TanStack Query
- Axios
- React Hook Form

---

# 📂 Project Structure

```
vision-ai/

├── backend/
│   ├── app/
│   ├── migrations/
│   ├── tests/
│   └── requirements/
│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── hooks/
│   ├── lib/
│   ├── store/
│   └── public/
│
├── docker/
├── docs/
└── README.md
```

---

# 🚀 Getting Started

## Clone

```bash
git clone https://github.com/Sumitb09/vision-ai.git

cd vision-ai
```

---

## Backend

```bash
cd backend

python -m venv .venv

source .venv/bin/activate

pip install -r requirements.txt

uvicorn app.main:app --reload
```

Backend:

```
http://localhost:8000
```

Swagger:

```
http://localhost:8000/docs
```

---

## Frontend

```bash
cd frontend

npm install

npm run dev
```

Frontend:

```
http://localhost:3000
```

---

# 📸 API Capabilities

| Endpoint | Description |
|-----------|-------------|
| `/auth/register-face` | Register face |
| `/auth/login-face` | Face login |
| `/multimodal/image` | Image understanding |
| `/multimodal/ocr` | OCR extraction |
| `/multimodal/document` | Document analysis |
| `/multimodal/chart` | Chart explanation |
| `/multimodal/screenshot` | Screenshot understanding |

---

# 🔒 Security

- JWT Authentication
- Password Hashing
- Face Authentication
- CORS Protection
- Rate Limiting
- Request Validation
- Secure File Upload

---

# 📈 Roadmap

- [x] Face Authentication
- [x] OCR
- [x] Image Understanding
- [x] Document Analysis
- [x] Semantic Embeddings
- [x] Modern Dashboard
- [ ] AI Chat with Documents
- [ ] Live Webcam Assistant
- [ ] Audio Understanding
- [ ] Agentic Workflow Engine
- [ ] Multi-Agent Collaboration
- [ ] Cloud Deployment

---

# 🤝 Contributing

Contributions are welcome!

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push your branch
5. Open a Pull Request

---

# 📄 License

This project is licensed under the MIT License.

---

# 👨‍💻 Author

**Sumit Bharti**

- GitHub: https://github.com/Sumitb09
- LinkedIn: https://linkedin.com/in/sumit-bharti-2660a0210

---

<p align="center">

⭐ If you found this project useful, consider giving it a star.

Built with ❤️ using FastAPI, Next.js, Gemini, PaddleOCR and modern AI technologies.

</p>
