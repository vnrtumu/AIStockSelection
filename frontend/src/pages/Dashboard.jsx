import React, { useState, useRef, useCallback } from 'react';
import AgentTimeline from '../components/AgentTimeline';
import VerdictPanel from '../components/VerdictPanel';
import ExecutionResult from '../components/ExecutionResult';

const AGENTS = [
  { id: 1, name: 'Results Fetcher', role: 'Earnings & Financials', icon: '📊', key: 'Agent 1' },
  { id: 4, name: 'Macro Intel', role: 'Geopolitics & News', icon: '🌍', key: 'Agent 4' },
  { id: 3, name: 'Institutions', role: 'Research Aggregation', icon: '🏦', key: 'Agent 3' },
  { id: 2, name: 'Analyst Rater', role: 'Conviction Scoring', icon: '⚖️', key: 'Agent 2' },
  { id: 5, name: 'Orchestrator', role: 'Consensus Engine', icon: '🧠', key: 'Agent 5' },
];

const TICKERS = [
  { symbol: 'INFY', name: 'Infosys Ltd', sector: 'IT Services' },
  { symbol: 'RELIANCE', name: 'Reliance Industries', sector: 'Conglomerate' },
  { symbol: 'TCS', name: 'Tata Consultancy', sector: 'IT Services' },
  { symbol: 'HDFCBANK', name: 'HDFC Bank Ltd', sector: 'Banking' },
];

const Dashboard = () => {
  const [messages, setMessages] = useState([]);
  const [verdict, setVerdict] = useState(null);
  const [loading, setLoading] = useState(false);
  const [activeTicker, setActiveTicker] = useState(null);
  const [activeAgent, setActiveAgent] = useState(null);
  const [completedAgents, setCompletedAgents] = useState(new Set());
  const [executionResult, setExecutionResult] = useState(null);
  const timelineRef = useRef(null);

  const getAgentStatus = useCallback((agent) => {
    if (completedAgents.has(agent.key)) return 'completed';
    if (activeAgent === agent.key) return 'active';
    return 'idle';
  }, [completedAgents, activeAgent]);

  const systemStatus = loading ? 'running' : verdict ? 'done' : 'idle';
  const statusLabel = loading ? 'Agents Debating' : verdict ? 'Verdict Ready' : 'System Idle';

  const triggerDebate = async (ticker) => {
    // Reset state
    setMessages([]);
    setVerdict(null);
    setLoading(true);
    setActiveTicker(ticker);
    setActiveAgent(null);
    setCompletedAgents(new Set());
    setExecutionResult(null);

    try {
      const response = await fetch(`http://localhost:8000/api/dashboard/debate-stream/${ticker}`);
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop(); // keep incomplete line in buffer

        for (const line of lines) {
          if (!line.startsWith('data: ')) continue;
          try {
            const data = JSON.parse(line.slice(6));

            if (data.type === 'agent_message') {
              const msg = data.message;
              setMessages(prev => [...prev, msg]);

              // Determine which agent is active
              const agentKey = msg.role.match(/Agent \d/)?.[0] || '';
              setActiveAgent(agentKey);

              // Mark previously active agents as completed
              setCompletedAgents(prev => {
                const next = new Set(prev);
                // All agents that already sent messages are completed except the current one
                next.add(agentKey);
                return next;
              });

              // Auto-scroll
              setTimeout(() => {
                timelineRef.current?.scrollTo({
                  top: timelineRef.current.scrollHeight,
                  behavior: 'smooth'
                });
              }, 100);
            }

            if (data.type === 'verdict') {
              setVerdict(data);
              setActiveAgent(null);
            }

            if (data.type === 'done') {
              setLoading(false);
            }
          } catch {
            // skip malformed JSON
          }
        }
      }
    } catch (error) {
      console.error('Stream error:', error);
      // Fallback to non-streaming endpoint
      try {
        const res = await fetch(`http://localhost:8000/api/dashboard/debate/${activeTicker || ticker}`);
        const data = await res.json();
        setMessages(data.messages || []);
        setVerdict({
          action: data.action,
          conviction_score: data.conviction_score,
          entry_zone: data.entry_zone,
          target: data.target,
          stop_loss: data.stop_loss,
          ticker: ticker,
        });
        // Mark all agents as completed
        setCompletedAgents(new Set(AGENTS.map(a => a.key)));
      } catch (err2) {
        console.error('Fallback also failed:', err2);
      }
    }
    setLoading(false);
  };

  const handleExecute = async () => {
    if (!activeTicker) return;
    setExecutionResult({ status: 'loading' });
    try {
      const res = await fetch(`http://localhost:8000/api/dashboard/execute/${activeTicker}`, { method: 'POST' });
      const data = await res.json();
      setExecutionResult(data);
    } catch {
      setExecutionResult({ status: 'ERROR', reason: 'Network error' });
    }
  };

  const handleReset = () => {
    setMessages([]);
    setVerdict(null);
    setActiveTicker(null);
    setActiveAgent(null);
    setCompletedAgents(new Set());
    setExecutionResult(null);
  };

  return (
    <>
      {/* Header */}
      <header className="app-header">
        <div className="app-header-left">
          <div className="logo-icon">⚡</div>
          <div>
            <h1 style={{ fontSize: '1.4rem', marginBottom: 0, lineHeight: 1 }}>TradingHive AI</h1>
            <span className="subtitle">Multi-Agent Consensus Engine</span>
          </div>
        </div>
        <div className={`status-pill ${systemStatus}`}>
          <span className="status-dot" />
          {statusLabel}
        </div>
      </header>

      {/* Main Grid */}
      <div className="main-layout">
        {/* Sidebar */}
        <aside className="sidebar">
          {/* Target Selector */}
          <div className="glass-panel">
            <span className="section-label">Select Target</span>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.75rem', margin: '0.5rem 0 1rem' }}>
              Choose a ticker to initiate the multi-agent debate pipeline.
            </p>
            <div className="ticker-list">
              {TICKERS.map(t => (
                <button
                  key={t.symbol}
                  className="ticker-btn"
                  onClick={() => triggerDebate(t.symbol)}
                  disabled={loading}
                >
                  <span className="ticker-sym">{t.symbol}</span>
                  <span className="ticker-name">{t.name}</span>
                </button>
              ))}
            </div>
          </div>

          {/* Agent Roster */}
          <div className="glass-panel">
            <span className="section-label">Agent Roster</span>
            <div className="agent-roster" style={{ marginTop: '0.75rem' }}>
              {AGENTS.map((agent) => {
                const status = getAgentStatus(agent);
                return (
                  <div key={agent.id} className={`agent-card-mini ${status}`}>
                    <div className="agent-icon" style={{
                      background: status === 'active' ? 'var(--info-bg)' :
                                  status === 'completed' ? 'var(--success-bg)' : 'var(--surface-2)',
                      border: `1px solid ${status === 'active' ? 'var(--info-border)' :
                              status === 'completed' ? 'var(--success-border)' : 'var(--glass-border)'}`
                    }}>
                      {agent.icon}
                    </div>
                    <div className="agent-meta">
                      <div className="agent-name">{agent.name}</div>
                      <div className="agent-role">{agent.role}</div>
                    </div>
                    <div className="agent-status-icon">
                      {status === 'active' && <span className="spin-slow">⏳</span>}
                      {status === 'completed' && '✓'}
                      {status === 'idle' && '○'}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Quick actions */}
          {(verdict || messages.length > 0) && (
            <button className="btn btn-outline" onClick={handleReset} style={{ width: '100%' }}>
              ↻ Reset & Start Over
            </button>
          )}
        </aside>

        {/* Main Content */}
        <main className="content-area">
          {/* Idle State */}
          {!activeTicker && messages.length === 0 && (
            <div className="glass-panel idle-state">
              <div className="idle-orb">🤖</div>
              <h2>Hive Mind Idle</h2>
              <p>Select a ticker from the sidebar to wake the agents and begin multi-turn cross-questioning analysis.</p>
            </div>
          )}

          {/* Debate Timeline */}
          {(messages.length > 0 || loading) && (
            <div className="glass-panel" style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
              <div className="debate-header">
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                  <span style={{ fontSize: '1.2rem' }}>💬</span>
                  <div>
                    <h2 style={{ margin: 0 }}>Agent Debate</h2>
                    <span className="ticker-tag" style={{ fontSize: '0.85rem' }}>{activeTicker}</span>
                  </div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <span className="turn-badge">{messages.length} messages</span>
                  {loading && <span className="turn-badge" style={{ borderColor: 'var(--info-border)', color: 'var(--info-color)' }}>Live</span>}
                </div>
              </div>

              <div
                ref={timelineRef}
                style={{ flex: 1, overflowY: 'auto', maxHeight: '500px', paddingRight: '0.5rem' }}
              >
                <AgentTimeline messages={messages} agents={AGENTS} />

                {/* Typing indicator while loading */}
                {loading && (
                  <div className="typing-indicator" style={{ marginLeft: '2rem' }}>
                    <div className="typing-dots">
                      <span /><span /><span />
                    </div>
                    <span className="typing-label">
                      {activeAgent ? `${AGENTS.find(a => a.key === activeAgent)?.name || 'Agent'} is analyzing...` : 'Initializing agents...'}
                    </span>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Verdict Panel */}
          {verdict && !executionResult && (
            <VerdictPanel
              verdict={verdict}
              onApprove={handleExecute}
              onDecline={() => setExecutionResult({ status: 'DECLINED' })}
            />
          )}

          {/* Execution Result */}
          {executionResult && executionResult.status !== 'loading' && (
            <ExecutionResult result={executionResult} />
          )}

          {/* Loading execution */}
          {executionResult?.status === 'loading' && (
            <div className="glass-panel" style={{ textAlign: 'center', padding: '2rem' }}>
              <div className="spin-slow" style={{ fontSize: '2rem', marginBottom: '1rem' }}>⚙️</div>
              <p style={{ color: 'var(--text-secondary)' }}>Agent 6 is revalidating and executing...</p>
            </div>
          )}
        </main>
      </div>
    </>
  );
};

export default Dashboard;
