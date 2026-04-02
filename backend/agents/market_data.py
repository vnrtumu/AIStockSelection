"""
Real-time market data fetcher for Indian equities (NSE/BSE).
Uses Google Finance for current prices and key metrics.
All agents reference this data so they never hallucinate prices.
"""
import re
import requests
from bs4 import BeautifulSoup
from datetime import datetime

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

# Google Finance URL pattern for NSE stocks
GF_URL = "https://www.google.com/finance/quote/{ticker}:NSE"


def _parse_price(text: str) -> float:
    """Extract numeric value from price strings like '₹1,340.20'."""
    if not text:
        return 0.0
    cleaned = re.sub(r"[₹,$\s]", "", text.strip())
    try:
        return float(cleaned.replace(",", ""))
    except ValueError:
        return 0.0


def _parse_market_cap(text: str) -> str:
    """Return market cap as-is (e.g. '18.06T INR')."""
    return text.strip() if text else "N/A"


def _parse_range(text: str) -> tuple:
    """Parse range strings like '₹1,328.00 - ₹1,358.00' into (low, high)."""
    if not text or "-" not in text:
        return (0.0, 0.0)
    parts = text.split("-")
    if len(parts) == 2:
        return (_parse_price(parts[0]), _parse_price(parts[1]))
    return (0.0, 0.0)


def fetch_market_snapshot(ticker: str) -> dict:
    """
    Fetch real-time market data from Google Finance for a given NSE ticker.
    Returns a dict with price, fundamentals, and metadata.
    """
    ticker_clean = ticker.upper().replace(".NS", "")
    url = GF_URL.format(ticker=ticker_clean)

    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        # ── Company Name ──
        name_el = soup.find("div", class_="zzDege")
        company_name = name_el.text.strip() if name_el else ticker_clean

        # ── Current Price ──
        price_el = soup.find("div", attrs={"data-last-price": True})
        current_price = float(price_el["data-last-price"]) if price_el else 0.0
        currency = price_el.get("data-currency-code", "INR") if price_el else "INR"

        # ── Day Change ──
        # The first YMlKec fxKbKc is the displayed price
        change_divs = soup.find_all("div", class_="JwB6zf")
        day_change_pct_str = change_divs[0].text.strip() if change_divs else "0%"
        day_change_pct = 0.0
        pct_match = re.search(r"([+-]?\d+\.?\d*)\s*%", day_change_pct_str)
        if pct_match:
            day_change_pct = float(pct_match.group(1))
            # Check if there's a minus sign in the parent element
            # Google shows negative changes with a separate indicator
            parent = change_divs[0].parent if change_divs else None
            if parent:
                parent_text = parent.get_text()
                if "−" in parent_text or "-" in parent_text.replace(day_change_pct_str, ""):
                    day_change_pct = -abs(day_change_pct)

        # ── Key Stats (label-value pairs) ──
        stats = {}
        rows = soup.find_all("div", class_="gyFHrc")
        for row in rows:
            label_el = row.find("div", class_="mfs7Fc")
            value_el = row.find("div", class_="P6K39c")
            if label_el and value_el:
                stats[label_el.text.strip().lower()] = value_el.text.strip()

        # Parse individual stats
        prev_close = _parse_price(stats.get("previous close", "0"))
        day_change = round(current_price - prev_close, 2) if current_price and prev_close else 0.0
        # Recalculate pct from actual numbers for accuracy
        if prev_close:
            day_change_pct = round((day_change / prev_close) * 100, 2)

        day_low, day_high = _parse_range(stats.get("day range", ""))
        week52_low, week52_high = _parse_range(stats.get("year range", ""))
        market_cap = _parse_market_cap(stats.get("market cap", ""))
        avg_volume = stats.get("avg volume", "N/A")
        pe_ratio = stats.get("p/e ratio", "N/A")
        dividend_yield = stats.get("dividend yield", "N/A")
        ceo = stats.get("ceo", "N/A")
        exchange = stats.get("primary exchange", "NSE")

        snapshot = {
            "ticker": ticker_clean,
            "company_name": company_name,
            "current_price": current_price,
            "currency": currency,
            "previous_close": prev_close,
            "day_change": day_change,
            "day_change_pct": day_change_pct,
            "day_high": day_high,
            "day_low": day_low,
            "week52_high": week52_high,
            "week52_low": week52_low,
            "market_cap": market_cap,
            "avg_volume": avg_volume,
            "pe_ratio": pe_ratio,
            "dividend_yield": dividend_yield,
            "ceo": ceo,
            "exchange": exchange,
            "source": "Google Finance",
            "url": url,
            "fetch_time": datetime.now().strftime("%Y-%m-%d %H:%M IST"),
        }

        return snapshot

    except Exception as e:
        return {
            "ticker": ticker_clean,
            "error": str(e),
            "current_price": 0,
            "source": "Google Finance",
            "fetch_time": datetime.now().strftime("%Y-%m-%d %H:%M IST"),
        }


def format_market_context(snapshot: dict) -> str:
    """
    Format the market snapshot as a concise context block
    that gets injected into every agent's prompt.
    """
    if snapshot.get("error"):
        return f"[Market Data Error: {snapshot['error']}. Use best available knowledge but NEVER invent prices.]"

    price = snapshot["current_price"]
    lines = [
        f"=== REAL-TIME MARKET DATA from Google Finance (as of {snapshot['fetch_time']}) ===",
        f"Company: {snapshot['company_name']}",
        f"NSE Ticker: {snapshot['ticker']} | Exchange: {snapshot['exchange']}",
        f"Source: {snapshot['url']}",
        f"",
        f"LIVE PRICE DATA:",
        f"  Current Price: ₹{price:,.2f}",
        f"  Previous Close: ₹{snapshot['previous_close']:,.2f}",
        f"  Day Change: ₹{snapshot['day_change']:+.2f} ({snapshot['day_change_pct']:+.2f}%)",
        f"  Day Range: ₹{snapshot['day_low']:,.2f} – ₹{snapshot['day_high']:,.2f}",
        f"  52-Week Range: ₹{snapshot['week52_low']:,.2f} – ₹{snapshot['week52_high']:,.2f}",
        f"",
        f"FUNDAMENTALS:",
        f"  Market Cap: {snapshot['market_cap']}",
        f"  P/E Ratio: {snapshot['pe_ratio']}",
        f"  Dividend Yield: {snapshot['dividend_yield']}",
        f"  Avg Volume: {snapshot['avg_volume']}",
        f"",
        f"══════════════════════════════════════════════════════════",
        f"CRITICAL INSTRUCTIONS FOR ALL AGENTS:",
        f"  • The ACTUAL current market price is ₹{price:,.2f}",
        f"  • ALL entry zones MUST be within 2-5% of ₹{price:,.2f}",
        f"  • Targets should be realistic (5-20% above current price)",
        f"  • Stop-losses should be 5-10% below current price",
        f"  • NEVER use any other price. NEVER hallucinate or invent numbers.",
        f"══════════════════════════════════════════════════════════",
    ]
    return "\n".join(lines)
