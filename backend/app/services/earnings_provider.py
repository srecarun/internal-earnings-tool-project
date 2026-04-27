import os
from datetime import date
from typing import Any, Dict, List

import httpx
from fastapi import HTTPException


MOCK_DATA: Dict[str, Dict[str, Any]] = {
    "AAPL": {
        "company_name": "Apple Inc.",
        "metrics": [
            {"label": "Revenue (Quarter)", "value": "$90.8B"},
            {"label": "EPS (Diluted)", "value": "$1.53"},
            {"label": "Gross Margin", "value": "46.6%"},
            {"label": "Operating Cash Flow", "value": "$28.8B"},
        ],
        "highlights": [
            "Services growth remained resilient with strong recurring revenue.",
            "Hardware demand improved in core premium segments.",
        ],
        "watchpoints": [
            "FX headwinds may pressure near-term reported growth.",
            "Regulatory pressure in key geographies may impact App Store economics.",
        ],
        "sources": [
            {
                "label": "Investor Relations - Apple Earnings",
                "url": "https://investor.apple.com",
            }
        ],
    },
    "MSFT": {
        "company_name": "Microsoft Corporation",
        "metrics": [
            {"label": "Revenue (Quarter)", "value": "$62.0B"},
            {"label": "EPS (Diluted)", "value": "$2.94"},
            {"label": "Cloud Growth", "value": "24%"},
            {"label": "Operating Margin", "value": "45.0%"},
        ],
        "highlights": [
            "Cloud and enterprise workloads continued to lead growth.",
            "AI product attach rates improved across commercial base.",
        ],
        "watchpoints": [
            "Capex intensity remains elevated due to infrastructure expansion.",
            "Competition in AI workloads could pressure pricing over time.",
        ],
        "sources": [
            {
                "label": "Investor Relations - Microsoft Earnings",
                "url": "https://www.microsoft.com/en-us/investor",
            }
        ],
    },
}


def _normalize_query(query: str) -> str:
    return query.strip().upper()


def _find_in_mock(query: str) -> Dict[str, Any] | None:
    normalized = _normalize_query(query)
    if normalized in MOCK_DATA:
        payload = MOCK_DATA[normalized].copy()
        payload["ticker"] = normalized
        payload["as_of_date"] = date.today()
        return payload

    for ticker, payload in MOCK_DATA.items():
        if query.lower() in payload["company_name"].lower():
            result = payload.copy()
            result["ticker"] = ticker
            result["as_of_date"] = date.today()
            return result
    return None


async def _fetch_from_fmp(query: str, api_key: str) -> Dict[str, Any] | None:
    async with httpx.AsyncClient(timeout=10.0) as client:
        search_res = await client.get(
            "https://financialmodelingprep.com/stable/search-symbol",
            params={"query": query, "apikey": api_key},
        )
        search_res.raise_for_status()
        search_data: List[Dict[str, Any]] = search_res.json()
        if not search_data:
            return None

        symbol = search_data[0].get("symbol")
        if not symbol:
            return None

        quote_res = await client.get(
            "https://financialmodelingprep.com/stable/quote",
            params={"symbol": symbol, "apikey": api_key},
        )
        quote_res.raise_for_status()
        quote_data: List[Dict[str, Any]] = quote_res.json()
        if not quote_data:
            return None

        quote = quote_data[0]
        company_name = quote.get("name") or symbol
        market_cap = quote.get("marketCap")
        pe_ratio = quote.get("pe")
        eps = quote.get("eps")
        price = quote.get("price")
        change_pct = quote.get("changesPercentage")

        metrics = [
            {"label": "Current Price", "value": f"${price:,.2f}" if price else "N/A"},
            {
                "label": "Market Cap",
                "value": f"${market_cap:,.0f}" if market_cap else "N/A",
            },
            {"label": "P/E Ratio", "value": f"{pe_ratio:.2f}" if pe_ratio else "N/A"},
            {"label": "EPS", "value": f"{eps:.2f}" if eps else "N/A"},
        ]

        highlights = [
            f"{company_name} is currently priced at ${price:,.2f}."
            if price
            else f"{company_name} quote is available for analysis.",
            "Live market profile retrieved from Financial Modeling Prep.",
        ]
        watchpoints = [
            f"Daily move is {change_pct:.2f}%."
            if change_pct is not None
            else "Daily move data is unavailable.",
            "Combine market profile with latest earnings release commentary for final view.",
        ]
        sources = [
            {"label": "Financial Modeling Prep Quote", "url": "https://site.financialmodelingprep.com/developer/docs"},
        ]

        return {
            "company_name": company_name,
            "ticker": symbol,
            "as_of_date": date.today(),
            "metrics": metrics,
            "highlights": highlights,
            "watchpoints": watchpoints,
            "sources": sources,
        }


async def fetch_earnings_data(query: str) -> Dict[str, Any]:
    if not query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")

    mock_payload = _find_in_mock(query)
    if mock_payload:
        return mock_payload

    fmp_api_key = os.getenv("FMP_API_KEY")
    if fmp_api_key:
        try:
            live_payload = await _fetch_from_fmp(query=query, api_key=fmp_api_key)
            if live_payload:
                return live_payload
        except httpx.HTTPError as exc:
            raise HTTPException(
                status_code=502,
                detail=f"Unable to fetch live market data: {exc}",
            ) from exc

    raise HTTPException(
        status_code=404,
        detail=(
            "No company found in mock dataset. Provide FMP_API_KEY for broader lookup "
            "or try a sample ticker like AAPL/MSFT."
        ),
    )
