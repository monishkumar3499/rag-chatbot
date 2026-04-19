import React, { useState, useEffect } from 'react'
import ReactDOM from 'react-dom/client'

// --- 1. PREMIUM DESIGN SYSTEM ---
const styles = `
  :root {
    --bg: #050505;
    --panel: #111111;
    --accent: #00A3FF;
    --accent-glow: rgba(0, 163, 255, 0.3);
    --text-primary: #f5f5f7;
    --text-secondary: #9ea4b0;
    --border: rgba(255, 255, 255, 0.08);
    --card-bg: rgba(255, 255, 255, 0.03);
    --font-heading: 'Outfit', sans-serif;
    --font-body: 'Inter', sans-serif;
  }

  * { box-sizing: border-box; }

  body {
    margin: 0;
    background-color: var(--bg);
    color: var(--text-primary);
    font-family: var(--font-body);
    -webkit-font-smoothing: antialiased;
    line-height: 1.6;
  }

  .app-container {
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 0 20px;
    transition: all 0.5s cubic-bezier(0.19, 1, 0.22, 1);
  }

  /* Centered state for landing */
  .app-container.landing {
    justify-content: center;
  }

  /* Results state for top search */
  .app-container.results {
    justify-content: flex-start;
    padding-top: 40px;
  }

  .header {
    text-align: center;
    margin-bottom: 40px;
    transition: all 0.5s;
  }

  .results .header {
    transform: scale(0.8);
    margin-bottom: 20px;
    opacity: 0.6;
  }

  h1 {
    font-family: var(--font-heading);
    font-weight: 700;
    font-size: clamp(2rem, 5vw, 3.5rem);
    margin: 0;
    letter-spacing: -0.02em;
    background: linear-gradient(135deg, #fff 0%, #a5a5a5 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }

  .search-wrapper {
    width: 100%;
    max-width: 720px;
    position: relative;
    z-index: 10;
  }

  .search-box {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 6px;
    display: flex;
    align-items: center;
    box-shadow: 0 20px 40px rgba(0,0,0,0.4);
    transition: all 0.3s;
  }

  .search-box:focus-within {
    border-color: var(--accent);
    box-shadow: 0 0 0 4px var(--accent-glow);
  }

  .search-box input {
    flex: 1;
    background: transparent;
    border: none;
    padding: 16px 20px;
    color: white;
    font-size: 1.1rem;
    outline: none;
    font-family: var(--font-body);
  }

  .search-box button {
    background: var(--accent);
    color: white;
    border: none;
    height: 44px;
    padding: 0 24px;
    border-radius: 14px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s;
    margin-right: 4px;
  }

  .search-box button:hover {
    filter: brightness(1.1);
    transform: translateY(-1px);
  }

  .search-box button:disabled {
    opacity: 0.5;
    cursor: wait;
  }

  /* Results Content */
  .results-content {
    width: 100%;
    max-width: 800px;
    margin-top: 40px;
    animation: slideUp 0.6s cubic-bezier(0.19, 1, 0.22, 1);
  }

  @keyframes slideUp {
    from { opacity: 0; transform: translateY(30px); }
    to { opacity: 1; transform: translateY(0); }
  }

  /* Sources Horizontal Bar */
  .sources-section {
    margin-bottom: 30px;
  }

  .sources-title {
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--text-secondary);
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .sources-grid {
    display: flex;
    gap: 10px;
    overflow-x: auto;
    padding-bottom: 10px;
    scrollbar-width: none;
  }
  .sources-grid::-webkit-scrollbar { display: none; }

  .source-chip {
    background: var(--card-bg);
    border: 1px solid var(--border);
    padding: 10px 16px;
    border-radius: 12px;
    white-space: nowrap;
    text-decoration: none;
    color: var(--text-primary);
    font-size: 0.85rem;
    display: flex;
    align-items: center;
    gap: 8px;
    transition: all 0.2s;
  }

  .source-chip:hover {
    background: rgba(255,255,255,0.06);
    border-color: var(--accent);
  }

  .source-icon {
    width: 16px;
    height: 16px;
    background: var(--accent);
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.6rem;
    font-weight: bold;
  }

  /* Answer Section */
  .answer-section {
    background: transparent;
    border-bottom: 1px solid var(--border);
    padding-bottom: 30px;
    margin-bottom: 30px;
  }

  .answer-text {
    font-size: 1.15rem;
    color: #e5e5e7;
    line-height: 1.7;
    margin-bottom: 24px;
  }

  .key-points {
    list-style: none;
    padding: 0;
    margin: 0;
  }

  .key-point {
    position: relative;
    padding-left: 28px;
    margin-bottom: 16px;
    color: var(--text-primary);
    font-size: 1.05rem;
  }

  .key-point::before {
    content: '';
    position: absolute;
    left: 4px;
    top: 10px;
    width: 6px;
    height: 6px;
    background: var(--accent);
    border-radius: 50%;
    box-shadow: 0 0 10px var(--accent);
  }

  /* Grid layouts for Startups/News */
  .detail-section {
    margin-top: 40px;
  }

  .detail-section h2 {
    font-family: var(--font-heading);
    font-size: 1.5rem;
    margin-bottom: 20px;
  }

  .card-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
    gap: 20px;
  }

  .content-card {
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 24px;
    transition: all 0.3s;
    height: 100%;
    display: flex;
    flex-direction: column;
  }

  .content-card:hover {
    background: rgba(255,255,255,0.05);
    transform: translateY(-4px);
    border-color: rgba(255,255,255,0.15);
  }

  .card-tag {
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    color: var(--accent);
    margin-bottom: 12px;
  }

  .content-card h3 {
    margin: 0 0 12px 0;
    font-size: 1.2rem;
    font-family: var(--font-heading);
  }

  .content-card p {
    color: var(--text-secondary);
    font-size: 0.95rem;
    margin: 0 0 20px 0;
    flex-grow: 1;
  }

  .card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 16px;
    border-top: 1px solid var(--border);
  }

  .read-more {
    color: var(--accent);
    text-decoration: none;
    font-size: 0.85rem;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .read-more:hover { text-decoration: underline; }

  .loading-container {
    padding: 80px 0;
    text-align: center;
    color: var(--text-secondary);
  }

  .loader {
    width: 40px;
    height: 40px;
    border: 3px solid var(--border);
    border-top-color: var(--accent);
    border-radius: 50%;
    animation: spin 1s linear infinite;
    margin: 0 auto 20px;
  }

  @keyframes spin { to { transform: rotate(360deg); } }

  .footer-creds {
    margin-top: auto;
    padding: 40px 0;
    color: #444;
    font-size: 0.8rem;
    text-align: center;
  }
`;

// --- 2. APPLICATION ---
function App() {
  const [q, setQ] = useState('');
  const [isLanding, setIsLanding] = useState(true);
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  const search = async () => {
    if (!q.trim()) return;
    setIsLanding(false);
    setLoading(true);
    setError(null);
    setData(null);
    try {
      const res = await fetch(`http://localhost:8000/chat?q=${encodeURIComponent(q)}`);
      if (!res.ok) throw new Error('Research failed. Please try again.');
      const val = await res.json();
      if (val.error) setError(val.error);
      else setData(val);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={`app-container ${isLanding ? 'landing' : 'results'}`}>
      <style>{styles}</style>
      
      <div className="header">
        <h1>AI Research Analyst</h1>
      </div>

      <div className="search-wrapper">
        <div className="search-box">
          <input 
            placeholder="Ask anything about AI trends, startups, or tech..." 
            value={q} 
            onChange={e => setQ(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && search()}
            autoFocus
          />
          <button onClick={search} disabled={loading}>
            {loading ? 'Thinking...' : 'Search'}
          </button>
        </div>
      </div>

      {loading && (
        <div className="loading-container">
          <div className="loader"></div>
          <p>Synthesizing records from multi-source index...</p>
        </div>
      )}

      {error && (
        <div className="results-content">
          <div className="content-card" style={{ borderColor: '#ff4444' }}>
            <h3 style={{ color: '#ff4444' }}>Notice</h3>
            <p>{error}</p>
          </div>
        </div>
      )}

      {data && (
        <div className="results-content">
          
          {/* Sources Chips */}
          <div className="sources-section">
            <div className="sources-title">
              <svg width="12" height="12" viewBox="0 0 12 12" fill="none"><path d="M1 3h10M1 6h10M1 9h6" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/></svg>
              Sources
            </div>
            <div className="sources-grid">
              {data.sources?.map((src, i) => (
                <a key={i} href={src.url} className="source-chip" target="_blank" rel="noreferrer">
                  <div className="source-icon">{src.title[0]}</div>
                  {src.title.length > 25 ? src.title.substring(0, 25) + '...' : src.title}
                </a>
              ))}
            </div>
          </div>

          {/* Core Answer */}
          <div className="answer-section">
            <div className="answer-text">
              {data.insights}
            </div>
            
            {data.key_points && (
              <ul className="key-points">
                {data.key_points.map((p, i) => (
                  <li key={i} className="key-point">{p}</li>
                ))}
              </ul>
            )}
          </div>

          {/* Innovation & Startups */}
          <div className="detail-section">
            <h2>Innovation & Startups</h2>
            <div className="card-grid">
              {data.startups?.map((s, i) => (
                <div key={i} className="content-card shadow-lg">
                  <div className="card-tag">Emerging Player</div>
                  <h3>{s.name}</h3>
                  <p>{s.description}</p>
                  <div className="card-footer">
                    {s.link && s.link !== "#" ? (
                      <a href={s.link} target="_blank" rel="noreferrer" className="read-more">Visit Profile →</a>
                    ) : <span>Early Stage</span>}
                  </div>
                </div>
              ))}
              {(!data.startups || data.startups.length === 0) && <p>Deep scan found no specific startups matching this criteria.</p>}
            </div>
          </div>

          {/* Intelligence Stream */}
          <div className="detail-section">
            <h2>Intelligence Stream</h2>
            <div className="card-grid">
              {data.news?.map((n, i) => (
                <div key={i} className="content-card">
                  <div className="card-tag">{n.source || 'Intelligence'}</div>
                  <h3>{n.title}</h3>
                  <p>{n.highlight}</p>
                  <div className="card-footer">
                    <a href={n.link} target="_blank" rel="noreferrer" className="read-more">Read Full Source →</a>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="footer-creds">
            Grounding engine: Gemini 2.0 Flash Lite &bull; Index: FAISS &bull; Sources: Real-time RSS
          </div>
        </div>
      )}
    </div>
  );
}

// --- 3. MOUNT ---
const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
