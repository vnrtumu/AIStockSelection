import React, { useState, useEffect, useRef } from 'react';

const FuzzySearchBar = ({ onSelect, disabled }) => {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [showDropdown, setShowDropdown] = useState(false);
  const [loading, setLoading] = useState(false);
  const searchRef = useRef(null);

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (searchRef.current && !searchRef.current.contains(event.target)) {
        setShowDropdown(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleSearch = async (val) => {
    setQuery(val);
    if (val.length < 2) {
      setResults([]);
      return;
    }

    setLoading(true);
    try {
      const response = await fetch(`http://localhost:8000/api/stocks/search?q=${val}`);
      const data = await response.json();
      setResults(data);
      setShowDropdown(true);
    } catch (error) {
      console.error('Search failed', error);
    }
    setLoading(false);
  };

  const clearSearch = () => {
    setQuery('');
    setResults([]);
    setShowDropdown(false);
  };

  const selectStock = (stock) => {
    setQuery(''); // Clear search on select to keep UI clean
    setShowDropdown(false);
    onSelect(stock.symbol);
  };

  return (
    <div className="search-container" ref={searchRef}>
      <div className="search-input-wrapper">
        <div className="search-glow-effect"></div>
        <input
          type="text"
          className="search-input"
          placeholder="SEARCH MARKET..."
          value={query}
          onChange={(e) => handleSearch(e.target.value)}
          onFocus={() => query.length >= 2 && setShowDropdown(true)}
          disabled={disabled}
        />
        <div className="search-actions">
            {query && (
                <button className="search-clear-btn" onClick={clearSearch}>✕</button>
            )}
            {loading ? (
                <div className="search-scanner-loader">
                    <div className="scanner-line"></div>
                </div>
            ) : (
                <span className="search-icon">🔍</span>
            )}
        </div>
      </div>

      {showDropdown && results.length > 0 && (
        <div className="search-dropdown glass-panel">
          <div className="dropdown-glitch-overlay"></div>
          {results.map((r) => (
            <div 
              key={r.symbol} 
              className="search-item" 
              onClick={() => selectStock(r)}
            >
              <div className="item-main">
                <span className="item-sym">{r.symbol}</span>
                <span className="item-name">{r.name}</span>
              </div>
              <div className="item-meta">
                <span className="item-exchange">NSE</span>
                <span className="item-arrow">→</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default FuzzySearchBar;

