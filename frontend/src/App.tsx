import { useState } from 'react';
import './index.css';

export default function App() {
  const [ticker, setTicker] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState('');

  const handleSearch = async () => {
    if (!ticker) return;
    setLoading(true);
    setError('');
    setResult(null);

    try {
      const response = await fetch('http://localhost:8000/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ticker: ticker }),
      });

      if (!response.ok) {
        throw new Error(`Error: ${response.statusText}`);
      }

      const data = await response.json();
      setResult(data);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <header className="header">
        <h1>StockInsight AI</h1>
        <p>Your automated financial analyst. Enter a ticker to trigger the multi-agent Data & RAG workflow for a comprehensive investment memo.</p>
      </header>
      
      <div className="search-section">
        <input 
          type="text" 
          className="search-input" 
          placeholder="e.g., AAPL, NVDA, TSLA" 
          value={ticker}
          onChange={(e) => setTicker(e.target.value.toUpperCase())}
          onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
        />
        <button 
          className="search-btn" 
          disabled={loading || !ticker}
          onClick={handleSearch}
        >
          {loading ? 'Analyzing...' : 'Analyze'}
        </button>
      </div>

      {loading && (
        <div className="glass-card" style={{ textAlign: 'center', padding: '3rem' }}>
          <div className="loading-text">
            <span>Agent Workflow is running...</span>
          </div>
          <p style={{ color: 'var(--text-secondary)', marginTop: '1rem', fontSize: '0.9rem' }}>
            Fetching quantitative data → Querying RAG Database → Synthesizing Memo
          </p>
        </div>
      )}

      {error && (
        <div className="glass-card" style={{ borderLeft: '4px solid var(--danger)' }}>
          <h3 style={{ color: 'var(--danger)', marginBottom: '0.5rem', marginTop: 0 }}>Analysis Failed</h3>
          <p>{error}</p>
        </div>
      )}

      {result && !loading && (
        <div className="results-container">
          <div className="glass-card memo-card">
            <h2 style={{ marginBottom: '1.5rem', color: 'white' }}>Analyst Memo</h2>
            <div style={{ whiteSpace: 'pre-wrap', color: '#e5e7eb', lineHeight: '1.7', fontFamily: 'monospace', fontSize: '0.95rem' }}>
              {result.memo}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
