import React, { useState } from 'react';

const ApprovalGate = ({ debateState }) => {
  const [approving, setApproving] = useState(false);
  const [declined, setDeclined] = useState(false);

  if (!debateState) return null;

  const handleApprove = () => {
    setApproving(true);
    // Simulate API Call to Agent 6 Executor
    fetch(`http://localhost:8000/api/dashboard/execute/${debateState.ticker}`, { method: 'POST' })
      .then(res => res.json())
      .then(data => {
        alert(data.message);
        setApproving(false);
      });
  };

  return (
    <div className="glass-panel">
      <h2>Debate Transcript: {debateState.ticker}</h2>
      
      <div style={{ marginBottom: "2rem", maxHeight: "400px", overflowY: "auto", paddingRight: "10px" }}>
        {debateState.messages.map((msg, idx) => (
          <div key={idx} className={`chat-bubble ${msg.type}`}>
            <span className="role">{msg.role}</span>
            {msg.content}
          </div>
        ))}
      </div>

      <div style={{ borderTop: "1px solid rgba(255,255,255,0.1)", paddingTop: "1rem" }}>
        <h3>Final Orchestrator Verdict</h3>
        <p><strong>Action:</strong> <span style={{ color: "var(--warning-color)" }}>{debateState.action}</span></p>
        <p><strong>Conviction Score:</strong> {debateState.conviction_score} / 10</p>
        <p><strong>Entry Zone:</strong> ₹{debateState.entry_zone[0]} - ₹{debateState.entry_zone[1]}</p>

        <div style={{ display: "flex", gap: "1rem", marginTop: "1.5rem" }}>
          {!declined && (
            <button 
              className="btn btn-success" 
              onClick={handleApprove}
              disabled={approving}
            >
              {approving ? "Executing..." : `Approve & Execute ${debateState.action}`}
            </button>
          )}
          <button 
            className="btn btn-danger" 
            onClick={() => setDeclined(true)}
            disabled={declined || approving}
          >
            {declined ? "Trade Declined" : "Decline Recommendation"}
          </button>
        </div>
      </div>
    </div>
  );
};

export default ApprovalGate;
