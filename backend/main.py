import os
import asyncio
import json
import httpx
import feedparser
import numpy as np
import faiss
import logging
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from google import genai
from google.genai import types

# --- 1. CONFIGURATION & LOGGING ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("apikey_gemini")
if not GEMINI_API_KEY:
    logger.error("CRITICAL: GEMINI_API_KEY not found in environment.")

# Initialize global Gemini Client once
client = genai.Client(api_key=GEMINI_API_KEY)

# Use recommended models
GEN_MODEL = "gemini-2.0-flash-lite"
EMBED_MODEL = "text-embedding-004"

# --- 2. VECTOR SEARCH (ENHANCED RAG) ---
class ResearchIndex:
    def __init__(self, client: genai.Client):
        self.client = client
        self.index = None
        self.documents = []
        self.embedding_dimension = 768  # Default for text-embedding-004

    async def create_index(self, texts: List[str]):
        """Creates a FAISS index from provided texts using Gemini embeddings."""
        if not texts:
            logger.warning("No texts provided for indexing.")
            return

        self.documents = texts
        try:
            # Batch embedding generation
            logger.info(f"Generating embeddings for {len(texts)} chunks...")
            
            # Using synchronous embed in an executor to prevent blocking
            # Or use batching if possible. The new SDK supports batching.
            response = self.client.models.embed_content(
                model=EMBED_MODEL,
                contents=texts,
                config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT")
            )
            
            # Extract embeddings
            embeddings_list = [e.values for e in response.embeddings]
            embeddings = np.array(embeddings_list).astype('float32')
            
            dimension = embeddings.shape[1]
            self.index = faiss.IndexFlatL2(dimension)
            self.index.add(embeddings)
            logger.info(f"Successfully indexed {len(texts)} documents with dimension {dimension}")
            
        except Exception as e:
            logger.error(f"FAIL: Embedding/Indexing failed: {str(e)}")
            self.index = None

    async def search(self, query: str, top_k=8) -> List[str]:
        """Searches the index for top_k relevant document chunks."""
        if self.index is None or not self.documents:
            logger.warning("Search attempted on empty or failed index.")
            return []
            
        try:
            response = self.client.models.embed_content(
                model=EMBED_MODEL,
                contents=[query],
                config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY")
            )
            
            q_emb = np.array([response.embeddings[0].values]).astype('float32')
            _, indices = self.index.search(q_emb, top_k)
            
            # Retrieve unique documents
            results = []
            for idx in indices[0]:
                if idx != -1 and idx < len(self.documents):
                    results.append(self.documents[idx])
            return results
        except Exception as e:
            logger.error(f"FAIL: Search failed: {str(e)}")
            return []

# --- 3. LIFECYCLE MANAGEMENT ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize shared httpx client
    app.state.http_client = httpx.AsyncClient(timeout=10.0)
    logger.info("Application startup: HTTP Client initialized.")
    yield
    # Cleanup
    await app.state.http_client.aclose()
    logger.info("Application shutdown: HTTP Client closed.")

app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

research_index = ResearchIndex(client)

# --- 4. MULTI-SOURCE RETRIEVAL ---
async def fetch_rss_feed(http_client: httpx.AsyncClient, url: str, source: str) -> List[Dict]:
    try:
        resp = await http_client.get(url)
        resp.raise_for_status()
        feed = feedparser.parse(resp.text)
        
        extracted = []
        for e in feed.entries[:12]:
            title = e.get("title", "No Title")
            summary_raw = e.get("summary", "") or e.get("description", "")
            summary = BeautifulSoup(summary_raw, "html.parser").get_text()[:600]
            link = e.get("link", "#")
            
            extracted.append({
                "title": title,
                "summary": summary,
                "url": link,
                "source": source
            })
        return extracted
    except Exception as e:
        logger.error(f"Error fetching {source}: {str(e)}")
        return []

async def retrieve_all(http_client: httpx.AsyncClient, query: str, variations: List[str]) -> List[Dict]:
    # Targeted search sources
    base_sources = [
        (f"https://news.google.com/rss/search?q={query.replace(' ', '+')}+AI&hl=en-US", "Google News"),
        ("https://techcrunch.com/category/artificial-intelligence/feed/", "TechCrunch"),
        ("https://www.producthunt.com/feed", "Product Hunt")
    ]
    
    # Add variations to broaden scope
    for v in variations[:2]:
        base_sources.append((f"https://news.google.com/rss/search?q={v.replace(' ', '+')}&hl=en-US", "Google News"))
    
    tasks = [fetch_rss_feed(http_client, url, name) for url, name in base_sources]
    results_lists = await asyncio.gather(*tasks)
    
    seen_urls = set()
    unique_data = []
    for res_list in results_lists:
        for item in res_list:
            if item["url"] not in seen_urls:
                seen_urls.add(item["url"])
                unique_data.append(item)
    return unique_data

# --- 5. CORE API ENDPOINTS ---
@app.get("/")
async def root():
    return {
        "status": "online",
        "service": "AI Research Analyst",
        "engine": GEN_MODEL,
        "embedding_engine": EMBED_MODEL
    }

@app.get("/chat")
async def research_chat(q: str = Query(...)):
    if not q.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    logger.info(f"Incoming Research Request: {q}")

    # Step 1: Query Expansion for better coverage
    try:
        expansion_prompt = f"Given the research query '{q}', provide 3 diverse search keywords/phrases focused on technical AI developments or startups. Respond ONLY with comma-separated values."
        exp_resp = client.models.generate_content(model=GEN_MODEL, contents=expansion_prompt)
        variations = [v.strip() for v in exp_resp.text.split(",")]
        logger.info(f"Expanded variations: {variations}")
    except Exception as e:
        logger.error(f"Query expansion failed: {e}")
        variations = [q]

    # Step 2: Retrieval
    data = await retrieve_all(app.state.http_client, q, variations)
    
    # If initial results are thin, try one more generalized search
    if len(data) < 5:
        logger.info("Thin data found, retrying with broader query...")
        data += await retrieve_all(app.state.http_client, f"{q} industry updates", [])

    if not data:
        return {
            "insights": "I couldn't find any recent external data on this specific topic. Please try a broader query.",
            "startups": [],
            "news": [],
            "sources": []
        }

    # Step 3: Embed & Search (RAG)
    # Construct corpus with source metadata for grounding
    corpus = [f"[Source: {d['source']}] | Title: {d['title']} | Content: {d['summary']}" for d in data]
    await research_index.create_index(corpus)
    relevant_context_list = await research_index.search(q, top_k=12)
    relevant_context = "\n\n".join(relevant_context_list)

    # Step 4: Final Synthesis (Perplexity Style)
    synth_prompt = f"""
    ROLE: Senior AI Research Analyst.
    TASK: Synthesize the provided context into a structured technical report on: {q}
    
    CONTEXT:
    {relevant_context}
    
    INSTRUCTIONS:
    - Use ONLY the provided context. If information is missing, say "Information not available".
    - Focus on technical innovations, strategic shifts, and startups.
    - Maintain a professional, neutral, and data-driven tone.
    - All startups mentioned MUST have a short description.
    
    OUTPUT FORMAT:
    You must return a valid JSON object with this EXACT structure:
    {{
      "insights": "Executive summary paragraph...",
      "key_points": ["Major technical breakthrough 1...", "Strategic shift 2...", "Market impact 3..."],
      "startups": [{{ "name": "...", "description": "...", "link": "..." }}],
      "news": [{{ "title": "...", "highlight": "...", "link": "...", "source": "..." }}],
      "sources": [{{ "title": "...", "url": "..." }}]
    }}
    
    STRICT RULES:
    1. No hallucination.
    2. Respond ONLY with the JSON block.
    3. Ensure JSON is valid and escaped.
    """
    
    try:
        ai_resp = client.models.generate_content(
            model=GEN_MODEL, 
            contents=synth_prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        
        # The generate_content with mime_type ensures we get valid JSON
        result = json.loads(ai_resp.text)
        
        # Add sources from the actual data for transparency
        result["sources"] = [{"title": d['title'], "url": d['url']} for d in data[:8]]
        
        logger.info("Successfully synthesized research report.")
        return result

    except Exception as e:
        logger.error(f"Synthesis FAIL: {str(e)}")
        # Graceful degradation
        return {
            "insights": "A technical report could not be synthesized at this time due to an AI processing error.",
            "startups": [],
            "news": [{"title": d['title'], "highlight": d['summary'][:200], "link": d['url'], "source": d['source']} for d in data[:5]],
            "sources": [{"title": d['title'], "url": d['url']} for d in data[:5]]
        }

if __name__ == "__main__":
    import uvicorn
    # Use standard 8000 for consistency
    uvicorn.run(app, host="0.0.0.0", port=8000)
