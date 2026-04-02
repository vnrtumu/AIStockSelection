import React from 'react';

const ExecutionResult = ({ result }) => {
  if (!result || result.status === 'loading') return null;

  if (result.status === 'DECLINED') {
    return (
      <div className="execution-result blocked">
        <h4>⛔ Trade Declined</h4>
        <p>You chose to decline this trade recommendation. Select another ticker or re-evaluate.</p>
      </div>
    );
  }

  if (result.status === 'BLOCKED') {
    return (
      <div className="execution-result blocked">
        <h4>🚫 Trade Blocked by Agent 6</h4>
        <p><strong>Reason:</strong> {result.reason}</p>
      </div>
    );
  }

  if (result.status === 'EXECUTED') {
    const trade = result.trade || {};
    return (
      <div className="execution-result success">
        <h4>✅ Trade Executed Successfully</h4>
        <p style={{ marginBottom: '0.75rem' }}><strong>Revalidation:</strong> {result.revalidation}</p>
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(100px, 1fr))',
          gap: '0.5rem',
          marginTop: '0.5rem',
          padding: '0.75rem',
          background: 'rgba(0,0,0,0.2)',
          borderRadius: '8px',
          fontFamily: "'JetBrains Mono', monospace",
          fontSize: '0.8rem',
        }}>
          <div><span style={{ opacity: 0.7 }}>Ticker:</span> {trade.ticker}</div>
          <div><span style={{ opacity: 0.7 }}>Action:</span> {trade.action}</div>
          <div><span style={{ opacity: 0.7 }}>Type:</span> {trade.order_type}</div>
          <div><span style={{ opacity: 0.7 }}>Broker:</span> {trade.broker}</div>
          <div><span style={{ opacity: 0.7 }}>Entry:</span> ₹{trade.entry_range?.[0]} – ₹{trade.entry_range?.[1]}</div>
          <div><span style={{ opacity: 0.7 }}>Target:</span> ₹{trade.target}</div>
          <div><span style={{ opacity: 0.7 }}>SL:</span> ₹{trade.stop_loss}</div>
          <div><span style={{ opacity: 0.7 }}>Status:</span> {trade.status}</div>
        </div>
      </div>
    );
  }

  // Error / unknown
  return (
    <div className="execution-result blocked">
      <h4>❌ Execution Error</h4>
      <p>{result.reason || 'An unknown error occurred.'}</p>
    </div>
  );
};

export default ExecutionResult;
