import { useState } from 'react'
import './App.css'
import { mediumApi } from './api'
import RecommendationCard from './RecommendationCard';
import CoverageChart from './CoverageChart';

function App() {
  const [activeTab, setActiveTab] = useState("sync");
  const [articles, setArticles] = useState([]);
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState("");
  const [recommendations, setRecommendations] = useState([]);
  const [coverage, setCoverage] = useState(null);

  const syncClaps = async () => {
    setLoading(true);
    setStatus("");
    try {
      const data = await mediumApi.sync();
      if (data.status === "error") {
        setStatus(data.message);
      } else {
        setArticles(data.articles || []);
        setStatus(`Success: Synced ${data.articles?.length || 0} articles!`);
      }
    } catch (e) {
      console.error(e);
      setStatus("Error: Failed to sync.");
    } finally {
      setLoading(false);
    }
  };

  const handleClearData = async () => {
    if (!confirm("Are you sure you want to clear your preferences?")) return;
    setLoading(true);
    try {
      const data = await mediumApi.clearData();
      setStatus(data.message);
      setArticles([]);
    } catch (e) {
      console.error(e);
      setStatus("Error: Failed to clear data.");
    } finally {
      setLoading(false);
    }
  };

  const analyzeGaps = async () => {
    setLoading(true);
    setStatus("");
    setCoverage(null);
    try {
      const data = await mediumApi.analyzeGaps();
      if (data.error) {
        setStatus(data.error);
      } else if (data.message) {
        setStatus(data.message);
      } else if (data.recommendations && data.recommendations.length === 0) {
        setStatus("No recommendations found (API returned 0 results).");
      }
      setRecommendations(data.recommendations || []);
      setCoverage(data.coverage || null);
    } catch (e) {
      console.error(e);
      setStatus("Error: Failed to analyze gaps.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <h1>Medium Intelligence Agent</h1>
      
      <div className="tabs">
        <button 
          className={`tab-button ${activeTab === 'sync' ? 'active' : ''}`}
          onClick={() => setActiveTab('sync')}
        >
          Sync Claps
        </button>
        <button 
          className={`tab-button ${activeTab === 'gaps' ? 'active' : ''}`}
          onClick={() => setActiveTab('gaps')}
        >
          Knowledge Gaps
        </button>
      </div>

      {activeTab === 'sync' && (
        <div className="card">
          <h2>Tool: Sync Medium Claps</h2>
          <div className="button-group">
            <button onClick={syncClaps} disabled={loading}>
              {loading ? "Syncing..." : "Run Sync"}
            </button>
            <button onClick={handleClearData} disabled={loading}>
              Clear Data
            </button>
          </div>
          {loading && <div className="spinner"></div>}
          {status && !loading && <p className="status-message">{status}</p>}
          
          {!loading && <div className="article-list">
            {articles.map((art, i) => (
              <div key={i} className="article-item">
                <h3>{art.title}</h3>
                <p className="article-meta">by {art.author} • {art.claps} Claps • Clapped on {art.clappedAt}</p>
              </div>
            ))}
          </div>
          }</div>
      )}

      {activeTab === 'gaps' && (
        <div className="card">
          <h2>Tool: Knowledge Gap Analysis</h2>
          <button onClick={analyzeGaps} disabled={loading}>
            {loading ? "Analyzing..." : "Find Gaps"}
          </button>
          {loading && <div className="spinner"></div>}
          {status && !loading && <p className="status-message">{status}</p>}
          {!loading && <CoverageChart coverage={coverage} />}
          {!loading && recommendations.map((rec, index) => (
            <RecommendationCard key={index} {...rec} />
          ))}
        </div>
      )}
    </div>
  )
}

export default App
