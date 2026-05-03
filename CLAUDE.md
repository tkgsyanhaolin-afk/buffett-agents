# Buffett-Style Multi-Agent Stock Evaluation System

This project provides a multi-agent stock evaluation system grounded in Warren Buffett's investment philosophy.

## Usage

Run the slash command with a ticker symbol:

```
/buffett AAPL
```

This triggers an 8-agent evaluation pipeline that produces a comprehensive investment memo.

## Architecture

```
Ticker → [Data Fetcher (Python)]
              ↓
    ┌─────────┼──────────┬──────────────┬──────────────┬─────────────┐
    ↓         ↓          ↓              ↓              ↓             ↓
 [Moat     [Owner     [Management   [Valuation    [Balance      [Industry
  Agent]   Earnings    Agent]        Agent]        Sheet &       Context
           Agent]                                  Risk Agent]   Agent]
    └─────────┴──────────┴──────────────┴──────────────┴─────────────┘
              ↓ (scores + analysis)
    [Charlie Munger Inversion Agent]
              ↓
    [Warren Synthesizer] → Final Memo + Verdict
```

## Setup

```bash
pip install -r requirements.txt
```

## Project Structure

- `data_fetcher.py` — Fetches financials via yfinance (owner earnings, ratios, balance sheet, holders)
- `prompts/` — Agent prompt files grounded in Buffett/Munger quotes and frameworks
- `.claude/commands/buffett.md` — The slash command definition
- `output/` — Generated investment memos (gitignored)
