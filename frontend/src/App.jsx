import React, { useState } from 'react';
import Dashboard from './pages/Dashboard';
import ResultsCalendar from './pages/ResultsCalendar';
import SwingHub from './pages/SwingHub';
import './index.css';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');

  return (
    <>
      <nav className="top-nav">
        <div className="nav-logo">
          <span className="logo-icon">⚡</span>
          <strong>TradingHive AI</strong>
        </div>
        <div className="nav-tabs">
          <button 
            className={`nav-tab ${activeTab === 'dashboard' ? 'active' : ''}`}
            onClick={() => setActiveTab('dashboard')}
          >
            Consensus Engine
          </button>
          <button 
            className={`nav-tab ${activeTab === 'swing' ? 'active' : ''}`}
            onClick={() => setActiveTab('swing')}
          >
            Swing Trading
          </button>
        </div>
      </nav>
      {activeTab === 'dashboard' && <Dashboard />}
      {activeTab === 'calendar' && <ResultsCalendar />}
      {activeTab === 'swing' && <SwingHub />}
    </>
  );
}

export default App;
