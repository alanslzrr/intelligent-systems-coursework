import os

import requests

FINNHUB_BASE = "https://finnhub.io/api/v1"


def get_live_stock_snapshot(symbol: str) -> str:
    token = os.getenv("FINNHUB_API_KEY")
    if not token:
        return "Finnhub API key is not configured."

    try:
        resp = requests.get(
            f"{FINNHUB_BASE}/quote",
            params={"symbol": symbol.upper(), "token": token},
            timeout=5,
        )
        resp.raise_for_status()
        q = resp.json()
    except requests.RequestException as e:
        return f"Could not fetch quote for '{symbol}': {e}"

    if not q or q.get("c") == 0:
        return f"No quote data found for symbol '{symbol}'."

    return (
        f"Symbol: {symbol.upper()} | "
        f"Price: ${q['c']:.2f} | "
        f"Change: {q['d']:+.2f} ({q['dp']:+.2f}%) | "
        f"Open: ${q['o']:.2f} | "
        f"High: ${q['h']:.2f} | "
        f"Low: ${q['l']:.2f} | "
        f"Prev Close: ${q['pc']:.2f}"
    )


TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_live_stock_snapshot",
        "description": "Get a real-time US stock quote (price, change, high, low, open, previous close) for a given ticker symbol. Only supports US-listed equities.",
        "parameters": {
            "type": "object",
            "required": ["symbol"],
            "properties": {
                "symbol": {
                    "type": "string",
                    "description": "Stock ticker symbol, e.g. AAPL, MSFT, TSLA",
                }
            },
        },
    },
}

AVAILABLE_TOOLS = {
    "get_live_stock_snapshot": get_live_stock_snapshot,
}
