import React, { useState, useEffect } from 'react';

const ResultsCalendar = () => {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [analyzingTicker, setAnalyzingTicker] = useState(null);
  const [analysisResults, setAnalysisResults] = useState({});
  const [isScanning, setIsScanning] = useState(false);
  const [topSwings, setTopSwings] = useState([]);

  useEffect(() => {
    const fetchEvents = async () => {
      try {
        const response = await fetch('http://localhost:8000/api/calendar/events');
        const data = await response.json();
        setEvents(data.events || []);
      } catch (error) {
        console.error('Failed to fetch events', error);
      }
      setLoading(false);
    };
    fetchEvents();
  }, []);

  const handleAnalyze = async (ticker) => {
    if (analysisResults[ticker]) return; // Already analyzed
    setAnalyzingTicker(ticker);
    try {
      const response = await fetch(`http://localhost:8000/api/calendar/analyze/${ticker}`, {
        method: 'POST'
      });
      const data = await response.json();
      setAnalysisResults(prev => ({
        ...prev,
        [ticker]: data
      }));
    } catch (error) {
      console.error('Failed to analyze', error);
      setAnalysisResults(prev => ({
        ...prev,
        [ticker]: { status: 'error', highlights: 'Failed to generate highlights.', score: 'N/A' }
      }));
    }
    setAnalyzingTicker(null);
  };

  const handleScanner = async () => {
    setIsScanning(true);
    setTopSwings([]);
    try {
      const response = await fetch('http://localhost:8000/api/calendar/swing-scanner', {
        method: 'POST'
      });
      const data = await response.json();
      if (data.status === 'success') {
        setTopSwings(data.top_10 || []);
      }
    } catch (error) {
      console.error('Scanner failed', error);
    }
    setIsScanning(false);
  };

  if (loading) {
    return (
      <div className="glass-panel" style={{ textAlign: 'center', padding: '3rem', margin: '2rem' }}>
        <div className="spin-slow" style={{ fontSize: '2rem' }}>📅</div>
        <p style={{ marginTop: '1rem', color: 'var(--text-secondary)' }}>Loading Results Calendar...</p>
      </div>
    );
  }

  return (
    <div className="calendar-container">
      <div className="glass-panel" style={{ margin: '2rem 2rem 0', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '1rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <span style={{ fontSize: '1.5rem' }}>📅</span>
          <div>
            <h2 style={{ margin: 0 }}>Earnings Results Calendar</h2>
            <span className="subtitle">Track upcoming dates and instantly analyze declared results using multi-agent intelligence.</span>
          </div>
        </div>
        <button 
          className={`btn ${isScanning ? 'btn-disabled' : 'btn-primary'}`} 
          onClick={handleScanner}
          disabled={isScanning}
          style={{ minWidth: '220px' }}
        >
          {isScanning ? '🔍 Scanning NSE Symbols...' : '🚀 Launch Swing Scanner (Top 10)'}
        </button>
      </div>

      {isScanning && (
        <div className="scanning-overlay">
          <div className="radar-sweep" />
          <p>Agents 1, 2, and 9 are auditing results for 5-8% quarterly alpha...</p>
        </div>
      )}

      {topSwings.length > 0 && (
        <div className="swing-leaderboard" style={{ margin: '2rem' }}>
          <div className="leaderboard-header">
            <h3>🎯 Top 10 High-Conviction Swing Picks</h3>
            <span className="target-note">Target: 5-8% Returns per Quarter</span>
          </div>
          <div className="leaderboard-grid">
            {topSwings.map((swing, idx) => (
              <div key={idx} className="leaderboard-card glass-panel">
                <div className="rank">#{idx + 1}</div>
                <div className="card-top">
                  <span className="ticker">{swing.ticker}</span>
                  <span className="score-badge">Conviction: {swing.score}/10</span>
                </div>
                <div className="price-details">
                    <div className="price-item">
                        <span className="label">Entry</span>
                        <span className="value">₹{swing.current_price}</span>
                    </div>
                    <div className="price-item target">
                        <span className="label">Target (5-8%)</span>
                        <span className="value">₹{swing.target_price}</span>
                    </div>
                </div>
                <div className="justification-box">
                  <p>{swing.justification.replace('QUALIFIED', '')}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="calendar-grid">
        {events.map((event, idx) => (
          <div key={idx} className={`glass-panel event-card ${event.status.toLowerCase()}`}>
            <div className="event-header">
              <div>
                <div className="ticker-tag">{event.ticker}</div>
                <div style={{ marginTop: '0.25rem', fontWeight: 600, color: 'var(--text-primary)' }}>{event.company_name}</div>
                {event.details && (
                  <div style={{ marginTop: '0.5rem', fontSize: '0.8rem', color: 'var(--text-muted)', fontStyle: 'italic', display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden' }}>
                    "{event.details}"
                  </div>
                )}
              </div>
              <div style={{ textAlign: 'right', minWidth: '85px' }}>
                <div className={`status-badge ${event.status.toLowerCase()}`}>{event.status}</div>
                <div style={{ marginTop: '0.25rem', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>{event.date}</div>
                <div style={{ marginTop: '0.1rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>{event.quarter}</div>
              </div>
            </div>

            {event.status === 'Declared' && !analysisResults[event.ticker] && (
              <button 
                className="btn btn-outline analyze-btn" 
                onClick={() => handleAnalyze(event.ticker)}
                disabled={analyzingTicker === event.ticker}
              >
                {analyzingTicker === event.ticker ? '⏳ Agents Analyzing...' : '⚡ Analyze Results using AI'}
              </button>
            )}

            {analysisResults[event.ticker] && (
              <div className="analysis-box">
                <div className="analysis-header">
                  <span style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <span>🧠</span> <strong>Agent Analysis Complete</strong>
                  </span>
                  <div className="score-badge">
                    <span>Conviction:</span>
                    <strong>{analysisResults[event.ticker].score}/10</strong>
                  </div>
                </div>
                
                <div className="highlight-section">
                  <p className="highlight-text">{analysisResults[event.ticker].highlights}</p>
                </div>
                {analysisResults[event.ticker].rating_text && (
                   <div className="rating-section">
                      <p className="rating-text">{analysisResults[event.ticker].rating_text}</p>
                   </div>
                )}
                
                {analysisResults[event.ticker].current_price && (
                    <div className="strategic-setup" style={{ marginTop: '1rem', borderTop: '1px solid var(--glass-border)', paddingTop: '1rem' }}>
                        <div style={{ fontSize: '0.75rem', color: 'var(--accent-cyan)', fontWeight: 700, marginBottom: '0.5rem', textTransform: 'uppercase' }}>
                            Strategic Trade Setup
                        </div>
                        <div className="price-details" style={{ marginBottom: '0.5rem' }}>
                            <div className="price-item">
                                <span className="label">Entry Zone</span>
                                <span className="value">₹{analysisResults[event.ticker].current_price}</span>
                            </div>
                            <div className="price-item target">
                                <span className="label">Exit Target (7%)</span>
                                <span className="value">₹{analysisResults[event.ticker].target_price}</span>
                            </div>
                        </div>
                        {analysisResults[event.ticker].is_swing_qualified && (
                            <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontStyle: 'italic' }}>
                                ✅ Qualified for Quarterly Momentum by Agent 9
                            </div>
                        )}
                    </div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

export default ResultsCalendar;
