import React, { useState } from 'react';

const VerdictPanel = ({ verdict, onApprove, onDecline }) => {
  const [approving, setApproving] = useState(false);
  const [declined, setDeclined] = useState(false);

  if (!verdict) return null;

  const score = typeof verdict.conviction_score === 'number' ? verdict.conviction_score : 5;
  const entryLow = verdict.entry_zone?.[0] ?? '—';
  const entryHigh = verdict.entry_zone?.[1] ?? '—';
  const actionClass = (verdict.action || 'HOLD').toUpperCase();

  const handleApprove = () => {
    setApproving(true);
    onApprove?.();
  };

  const handleDecline = () => {
    setDeclined(true);
    onDecline?.();
  };

  return (
    <div className="verdict-panel">
      <div className="verdict-header">
        <span style={{ fontSize: '1.3rem' }}>🏁</span>
        <h3 style={{ margin: 0 }}>Final Orchestrator Verdict</h3>
        <div className={`verdict-action ${actionClass}`}>{actionClass}</div>
      </div>

      <div className="verdict-metrics">
        <div className="metric-card">
          <div className="metric-label">Conviction</div>
          <div className="metric-value score">{score.toFixed(1)}/10</div>
          <div className="conviction-bar">
            <div className="conviction-fill" style={{ width: `${score * 10}%` }} />
          </div>
        </div>
        <div className="metric-card">
          <div className="metric-label">Entry Zone</div>
          <div className="metric-value">₹{entryLow} – ₹{entryHigh}</div>
        </div>
        <div className="metric-card">
          <div className="metric-label">Target</div>
          <div className="metric-value" style={{ color: 'var(--success-color)' }}>
            ₹{verdict.target ?? '—'}
          </div>
        </div>
        <div className="metric-card">
          <div className="metric-label">Stop Loss</div>
          <div className="metric-value" style={{ color: 'var(--danger-color)' }}>
            ₹{verdict.stop_loss ?? '—'}
          </div>
        </div>
      </div>

      <div className="verdict-actions">
        {!declined && (
          <button
            className="btn btn-success"
            onClick={handleApprove}
            disabled={approving}
            style={{ flex: 1 }}
          >
            {approving ? '⏳ Executing…' : `✓ Approve & Execute ${actionClass}`}
          </button>
        )}
        <button
          className="btn btn-danger"
          onClick={handleDecline}
          disabled={declined || approving}
          style={{ flex: declined ? 1 : 'none', minWidth: '160px' }}
        >
          {declined ? '✗ Trade Declined' : '✗ Decline'}
        </button>
      </div>
    </div>
  );
};

export default VerdictPanel;
