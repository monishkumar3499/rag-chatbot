# AI Research Chatbot 🚀

A high-fidelity, RAG-powered research analyst that synthesizes real-time intelligence from multi-source web streams.

## ✨ Features
- **Real-time Grounding**: Scrapes Google News, TechCrunch, and Product Hunt for the latest tech developments.
- **RAG Architecture**: Uses FAISS and Gemini Embeddings (`text-embedding-004`) for high-precision semantic retrieval.
- **Perplexity-style UI**: A search-centric, premium React interface with summarized key points and source tracking.
- **Advanced Synthesis**: Powered by Gemini 2.0 Flash Lite for technical insights and startup discovery.

## 🛠️ Stack
- **Backend**: FastAPI, google-genai, FAISS, BeautifulSoup, Feedparser.
- **Frontend**: React, Vite, Premium CSS (Glassmorphism).

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.9+
- Node.js & npm

### 2. Setup Backend
```bash
cd backend
pip install -r requirements.txt
# Add your GEMINI_API_KEY to a .env file
python main.py
```

### 3. Setup Frontend
```bash
cd frontend
npm install
npm run dev
```

## 🔒 License
MIT
