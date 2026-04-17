"""
Search Resolver Service

Handles fuzzy matching and alias resolution for 5000+ Indian stocks.
Maps brand names (e.g., Zomato) to official symbols (e.g., ETERNAL).
"""
import json
import os
from difflib import get_close_matches

# Common Aliases (Brand -> Listed Name / Symbol)
ALIAS_MAP = {
    "ZOMATO": {"symbol": "ZOMATO", "name": "Zomato Ltd"},
    "ETERNAL": {"symbol": "ZOMATO", "name": "Zomato Ltd (Eternal)"},
    "PAYTM": {"symbol": "PAYTM", "name": "One 97 Communications Ltd"},
    "ONE97": {"symbol": "PAYTM", "name": "One 97 Communications Ltd"},
    "NYKAA": {"symbol": "NYKAA", "name": "FSN E-Commerce Ventures Ltd"},
    "DELHIVERY": {"symbol": "DELHIVERY", "name": "Delhivery Ltd"},
    "TATA": {"symbol": "TCS", "name": "Tata Consultancy Services Ltd"}, # Example of ambiguous search
    "RELIANCE": {"symbol": "RELIANCE", "name": "Reliance Industries Ltd"},
}

class SearchResolver:
    def __init__(self):
        # In a real app, load this from EQUITY_L.csv
        # Comprehensive Demo List (Simulating NSE 100)
        self.stocks = [
            {"symbol": "INFY", "name": "Infosys Ltd"},
            {"symbol": "RELIANCE", "name": "Reliance Industries Ltd"},
            {"symbol": "TCS", "name": "Tata Consultancy Services Ltd"},
            {"symbol": "HDFCBANK", "name": "HDFC Bank Ltd"},
            {"symbol": "ZOMATO", "name": "Zomato Ltd"},
            {"symbol": "PAYTM", "name": "One 97 Communications Ltd"},
            {"symbol": "NYKAA", "name": "FSN E-Commerce Ventures Ltd"},
            {"symbol": "BHARTIARTL", "name": "Bharti Airtel Ltd"},
            {"symbol": "ICICIBANK", "name": "ICICI Bank Ltd"},
            {"symbol": "SBIN", "name": "State Bank of India"},
            {"symbol": "ITC", "name": "ITC Ltd"},
            {"symbol": "WIPRO", "name": "Wipro Ltd"},
            {"symbol": "ASIANPAINT", "name": "Asian Paints Ltd"},
            {"symbol": "HINDUNILVR", "name": "Hindustan Unilever Ltd"},
            {"symbol": "BAJFINANCE", "name": "Bajaj Finance Ltd"},
            {"symbol": "MARUTI", "name": "Maruti Suzuki India Ltd"},
            {"symbol": "TITAN", "name": "Titan Company Ltd"},
            {"symbol": "ADANIENT", "name": "Adani Enterprises Ltd"},
        ]
        self.all_symbols = [s["symbol"] for s in self.stocks]
        self.all_names = [s["name"] for s in self.stocks]

    def search(self, query: str):
        query = query.upper().strip()
        if not query:
            return []
        
        results = []
        seen_symbols = set()

        def add_results(matches):
            for m in matches:
                if m["symbol"] not in seen_symbols:
                    results.append(m)
                    seen_symbols.add(m["symbol"])

        # 1. Exact Symbol or Alias Match
        if query in ALIAS_MAP:
            add_results([ALIAS_MAP[query]])
        
        exact_sym = [s for s in self.stocks if s["symbol"] == query]
        add_results(exact_sym)

        # 2. Prefix Match (Symbols starting with query)
        prefix_matches = [s for s in self.stocks if s["symbol"].startswith(query)]
        # Sort by length to prioritize shorter, more pertinent symbols
        prefix_matches.sort(key=lambda x: len(x["symbol"]))
        add_results(prefix_matches)

        # 3. Name Substring Match
        name_substrings = [s for s in self.stocks if query in s["name"].upper()]
        add_results(name_substrings)

        # 4. Fuzzy Match (Strict last resort)
        # Use a high cutoff to avoid mismatches like ITC -> TCS
        fuzzy_symbols = get_close_matches(query, self.all_symbols, n=3, cutoff=0.8)
        fuzzy_matches = [s for s in self.stocks if s["symbol"] in fuzzy_symbols]
        add_results(fuzzy_matches)

        return results[:10]


    def get_stock_by_symbol(self, symbol: str):
        for s in self.stocks:
            if s["symbol"] == symbol.upper():
                return s
        return None
