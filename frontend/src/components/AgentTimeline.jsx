import React from 'react';

const AGENT_COLORS = {
  'Agent 1': { bg: 'rgba(96,165,250,0.12)', border: 'rgba(96,165,250,0.3)', text: '#60a5fa', icon: '📊' },
  'Agent 2': { bg: 'rgba(52,211,153,0.12)', border: 'rgba(52,211,153,0.3)', text: '#34d399', icon: '⚖️' },
  'Agent 3': { bg: 'rgba(167,139,250,0.12)', border: 'rgba(167,139,250,0.3)', text: '#a78bfa', icon: '🏦' },
  'Agent 4': { bg: 'rgba(251,191,36,0.12)', border: 'rgba(251,191,36,0.3)', text: '#fbbf24', icon: '🌍' },
  'Agent 5': { bg: 'rgba(34,211,238,0.12)', border: 'rgba(34,211,238,0.3)', text: '#22d3ee', icon: '🧠' },
};

function getAgentKey(role) {
  const match = role.match(/Agent \d/);
  return match ? match[0] : null;
}

const AgentTimeline = ({ messages, agents }) => {
  return (
    <div className="timeline">
      {messages.map((msg, idx) => {
        const agentKey = getAgentKey(msg.role);
        const colors = AGENT_COLORS[agentKey] || AGENT_COLORS['Agent 1'];
        const msgType = msg.type || 'info';

        return (
          <div
            key={idx}
            className={`timeline-item ${msgType}`}
            style={{ animationDelay: `${idx * 0.08}s` }}
          >
            <div className="timeline-dot" />
            <div className="message-card">
              <div className="message-card-header">
                <div
                  className="agent-avatar"
                  style={{
                    background: colors.bg,
                    border: `1px solid ${colors.border}`,
                  }}
                >
                  {colors.icon}
                </div>
                <span className="agent-label" style={{ color: colors.text }}>
                  {msg.role}
                </span>
                <span className={`msg-type ${msgType}`}>{msgType}</span>
              </div>
              <div className="message-body">{msg.content}</div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

export default AgentTimeline;
