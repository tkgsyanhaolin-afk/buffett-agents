#!/usr/bin/env python3
"""
Fetches comprehensive financial data for Buffett-style stock analysis.
Usage: python3 data_fetcher.py AAPL
Output: JSON to stdout with 10-year financials, balance sheet, cash flow, and company info.
"""

import sys
import json
import yfinance as yf
import pandas as pd
from datetime import datetime


def safe_val(v):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return None
    if isinstance(v, (pd.Timestamp, datetime)):
        return str(v)
    if isinstance(v, (int, float)):
        return round(v, 2)
    return str(v)


def series_to_dict(series):
    if series is None:
        return {}
    return {str(k): safe_val(v) for k, v in series.items()}


def df_to_yearly_dict(df):
    if df is None or df.empty:
        return {}
    result = {}
    for col in df.columns:
        year_key = str(col.year) if hasattr(col, "year") else str(col)
        result[year_key] = {str(idx): safe_val(val) for idx, val in df[col].items()}
    return result


def compute_owner_earnings(financials, cashflow):
    """Owner Earnings = Net Income + D&A - Maintenance CapEx (estimated as 70% of total capex)."""
    owner_earnings = {}
    for year in financials:
        net_income = financials[year].get("Net Income", 0) or 0
        da = financials[year].get("Depreciation And Amortization", 0) or 0
        if not da:
            da = (cashflow.get(year, {}).get("Depreciation And Amortization", 0) or 0)

        total_capex = abs(cashflow.get(year, {}).get("Capital Expenditure", 0) or 0)
        maintenance_capex = total_capex * 0.70
        growth_capex = total_capex * 0.30

        oe = net_income + da - maintenance_capex
        owner_earnings[year] = {
            "net_income": round(net_income, 2),
            "depreciation_amortization": round(da, 2),
            "total_capex": round(total_capex, 2),
            "maintenance_capex_est": round(maintenance_capex, 2),
            "growth_capex_est": round(growth_capex, 2),
            "owner_earnings": round(oe, 2),
        }
    return owner_earnings


def compute_ratios(financials, balance_sheet, cashflow, info):
    ratios = {}
    years = sorted(financials.keys())
    for year in years:
        f = financials.get(year, {})
        bs = balance_sheet.get(year, {})
        cf = cashflow.get(year, {})

        total_equity = bs.get("Stockholders Equity", 0) or 0
        total_assets = bs.get("Total Assets", 0) or 0
        total_debt = bs.get("Total Debt", 0) or 0
        net_income = f.get("Net Income", 0) or 0
        revenue = f.get("Total Revenue", 0) or 0
        gross_profit = f.get("Gross Profit", 0) or 0
        operating_income = f.get("Operating Income", 0) or 0
        interest_expense = abs(f.get("Interest Expense", 0) or 0)
        ebit = f.get("EBIT", 0) or 0

        roe = (net_income / total_equity * 100) if total_equity else None
        roa = (net_income / total_assets * 100) if total_assets else None
        debt_to_equity = (total_debt / total_equity) if total_equity else None
        gross_margin = (gross_profit / revenue * 100) if revenue else None
        operating_margin = (operating_income / revenue * 100) if revenue else None
        net_margin = (net_income / revenue * 100) if revenue else None
        interest_coverage = (ebit / interest_expense) if interest_expense else None

        ratios[year] = {
            "roe_pct": round(roe, 2) if roe else None,
            "roa_pct": round(roa, 2) if roa else None,
            "debt_to_equity": round(debt_to_equity, 2) if debt_to_equity else None,
            "gross_margin_pct": round(gross_margin, 2) if gross_margin else None,
            "operating_margin_pct": round(operating_margin, 2) if operating_margin else None,
            "net_margin_pct": round(net_margin, 2) if net_margin else None,
            "interest_coverage": round(interest_coverage, 2) if interest_coverage else None,
        }
    return ratios


def fetch_data(ticker_symbol):
    t = yf.Ticker(ticker_symbol)

    info = t.info or {}

    financials = df_to_yearly_dict(t.financials)
    balance_sheet = df_to_yearly_dict(t.balance_sheet)
    cashflow = df_to_yearly_dict(t.cashflow)

    owner_earnings = compute_owner_earnings(financials, cashflow)
    ratios = compute_ratios(financials, balance_sheet, cashflow, info)

    holders = {}
    try:
        inst = t.institutional_holders
        if inst is not None and not inst.empty:
            holders["institutional_top10"] = inst.head(10).to_dict(orient="records")
    except Exception:
        pass
    try:
        insiders = t.insider_transactions
        if insiders is not None and not insiders.empty:
            holders["insider_transactions_recent"] = insiders.head(20).to_dict(orient="records")
    except Exception:
        pass

    company_overview = {
        "ticker": ticker_symbol.upper(),
        "name": info.get("longName", info.get("shortName", ticker_symbol)),
        "sector": info.get("sector"),
        "industry": info.get("industry"),
        "description": info.get("longBusinessSummary"),
        "market_cap": info.get("marketCap"),
        "enterprise_value": info.get("enterpriseValue"),
        "current_price": info.get("currentPrice", info.get("regularMarketPrice")),
        "52w_high": info.get("fiftyTwoWeekHigh"),
        "52w_low": info.get("fiftyTwoWeekLow"),
        "pe_trailing": info.get("trailingPE"),
        "pe_forward": info.get("forwardPE"),
        "peg_ratio": info.get("pegRatio"),
        "price_to_book": info.get("priceToBook"),
        "dividend_yield": info.get("dividendYield"),
        "payout_ratio": info.get("payoutRatio"),
        "beta": info.get("beta"),
        "shares_outstanding": info.get("sharesOutstanding"),
        "float_shares": info.get("floatShares"),
        "insider_pct": info.get("heldPercentInsiders"),
        "institution_pct": info.get("heldPercentInstitutions"),
        "revenue_growth": info.get("revenueGrowth"),
        "earnings_growth": info.get("earningsGrowth"),
        "currency": info.get("currency", "USD"),
        "exchange": info.get("exchange"),
        "country": info.get("country"),
        "employees": info.get("fullTimeEmployees"),
    }

    result = {
        "fetched_at": datetime.now().isoformat(),
        "company_overview": company_overview,
        "income_statement": financials,
        "balance_sheet": balance_sheet,
        "cash_flow": cashflow,
        "owner_earnings": owner_earnings,
        "key_ratios": ratios,
        "holders": holders,
    }

    return result


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 data_fetcher.py <TICKER>", file=sys.stderr)
        sys.exit(1)

    ticker = sys.argv[1].upper()
    print(f"Fetching data for {ticker}...", file=sys.stderr)

    data = fetch_data(ticker)

    json.dump(data, sys.stdout, indent=2, default=str)
    print(file=sys.stderr)
    print(f"Done. Got {len(data['income_statement'])} years of financials.", file=sys.stderr)


if __name__ == "__main__":
    main()
