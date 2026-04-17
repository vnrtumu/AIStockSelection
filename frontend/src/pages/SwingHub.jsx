import React, { useState } from 'react';

const SwingHub = () => {
  const [activeTab, setActiveTab] = useState('equities');
  const [isScanning, setIsScanning] = useState(false);
  const [results, setResults] = useState({ omega_picks: [], alpha_bets: [] });

  const handleSweep = async (tab) => {
    setIsScanning(true);
    setResults({ omega_picks: [], alpha_bets: [] });
    const endpoint = tab === 'equities' ? 'sweep' : 'etf-sweep';
    
    try {
        const response = await fetch(`http://localhost:8000/api/intelligence/${endpoint}`, {
            method: 'POST'
        });
        const data = await response.json();
        if (data.status === 'success') {
            setResults(data.results);
        }
    } catch (error) {
        console.error('Sweep failed', error);
    }
    setIsScanning(false);
  };

  const renderCard = (pick, type) => (
    <div key={pick.ticker} className={`leaderboard-card glass-panel ${type}`}>
      <div className="rank">{type === 'omega' ? 'Ω' : 'α'}</div>
      <div className="card-top">
        <span className="ticker">{pick.ticker}</span>
        <span className="score-badge">Conviction: {pick.score}/10</span>
      </div>
      
      <div className="price-details" style={{ marginBottom: '1rem' }}>
        <div className="price-item">
          <span className="label">Entry</span>
          <span className="value">₹{pick.price}</span>
        </div>
        <div className="price-item target">
          <span className="label">Target (+7%)</span>
          <span className="value">₹{pick.target}</span>
        </div>
      </div>

      <div className="intelligence-grid" style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '0.75rem' }}>
        <div className="intel-segment strategy">
          <div className="label-sm">🎯 Strategy Audit</div>
          <p>{pick.strategy.replace('QUALIFIED', '').trim()}</p>
        </div>
        <div className="intel-segment macro">
          <div className="label-sm">🌍 360° Macro Audit</div>
          <p>{pick.macro.replace('MACRO TAILWIND', '').trim()}</p>
        </div>
      </div>
    </div>
  );

  return (
    <div className="hub-container" style={{ padding: '2rem' }}>
      <div className="glass-panel hub-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <div>
          <h1>Swing Intelligence Hub</h1>
          <p className="subtitle">360° Multi-Agent Audit across 5000+ Stocks & Sectoral ETFs</p>
        </div>
        <div className="hub-tabs" style={{ display: 'flex', gap: '1rem' }}>
          <button 
            className={`btn ${activeTab === 'equities' ? 'btn-primary' : 'btn-outline'}`}
            onClick={() => { setActiveTab('equities'); setResults({ omega_picks: [], alpha_bets: [] }); }}
          >
            Equities Radar
          </button>
          <button 
            className={`btn ${activeTab === 'etf' ? 'btn-primary' : 'btn-outline'}`}
            onClick={() => { setActiveTab('etf'); setResults({ omega_picks: [], alpha_bets: [] }); }}
          >
            ETF Sector Alpha
          </button>
        </div>
      </div>

      <div style={{ textAlign: 'center', marginBottom: '3rem' }}>
          <button 
            className={`btn btn-primary btn-lg ${isScanning ? 'pulse' : ''}`}
            onClick={() => handleSweep(activeTab)}
            disabled={isScanning}
            style={{ padding: '1.5rem 3rem', fontSize: '1.25rem', borderRadius: '50px', boxShadow: '0 0 30px rgba(0, 229, 255, 0.3)' }}
          >
            {isScanning ? '⚡ AGENTS PERFORMING 360° AUDIT...' : `🚀 Launch ${activeTab === 'equities' ? '5000-Stock' : 'ETF'} Intelligence Sweep`}
          </button>
      </div>

      {isScanning && (
        <div className="scanning-overlay" style={{ marginTop: '-2rem' }}>
          <div className="radar-sweep" />
          <p>Analyzing News, Macro Data, and Geo-political Headwinds...</p>
        </div>
      )}

      {results.omega_picks.length > 0 && (
        <div className="sweep-results" style={{ animation: 'slideInUp 0.8s ease-out' }}>
          <section className="omega-tier" style={{ marginBottom: '3rem' }}>
            <h2 className="section-title"><span style={{ color: 'var(--accent-cyan)' }}>Ω</span> High-Conviction "Omega" Picks (Top 10)</h2>
            <div className="leaderboard-grid">
              {results.omega_picks.map(p => renderCard(p, 'omega'))}
            </div>
          </section>

          <section className="alpha-tier">
            <h2 className="section-title"><span style={{ color: 'var(--accent-amber)' }}>α</span> Alpha Bets (Next 10)</h2>
            <div className="leaderboard-grid">
              {results.alpha_bets.map(p => renderCard(p, 'alpha'))}
            </div>
          </section>
        </div>
      )}
    </div>
  );
};

export default SwingHub;
