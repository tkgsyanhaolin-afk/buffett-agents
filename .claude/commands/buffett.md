# Buffett-Style Stock Evaluation

Evaluate the stock ticker **$ARGUMENTS** using Warren Buffett's investment framework with a multi-agent system.

## Step 1: Fetch Financial Data

Run the data fetcher to get comprehensive financial data:

```bash
python3 data_fetcher.py $ARGUMENTS
```

Save the full JSON output. Verify it contains: company_overview, income_statement, balance_sheet, cash_flow, owner_earnings, key_ratios, and holders. If it fails or returns incomplete data, inform the user and stop.

## Step 2: Read All Agent Prompts

Read all prompt files from the `prompts/` directory:
- `prompts/moat_analyst.md`
- `prompts/owner_earnings.md`
- `prompts/management.md`
- `prompts/valuation.md`
- `prompts/balance_sheet.md`
- `prompts/industry.md`
- `prompts/munger_inversion.md`
- `prompts/warren_synthesizer.md`

## Step 3: Run 6 Specialist Agents in Parallel

Spawn **all 6 agents simultaneously** using the Agent tool. Each agent receives its prompt file content plus the relevant financial data extracted from Step 1. Provide each agent with the specific data points it needs (don't dump the entire JSON — extract the relevant sections).

The 6 specialist agents:

| Agent | Prompt File | Key Data Needed |
|-------|-------------|-----------------|
| Moat Analyst | `moat_analyst.md` | company_overview, revenue/margin trends, holders |
| Owner Earnings | `owner_earnings.md` | owner_earnings, cash_flow, income_statement, company_overview |
| Management | `management.md` | key_ratios (ROE, D/E), holders (insider transactions), cash_flow (buybacks, dividends, capex) |
| Valuation | `valuation.md` | owner_earnings, company_overview (price, shares, PE, PEG), growth rates |
| Balance Sheet | `balance_sheet.md` | balance_sheet, key_ratios, owner_earnings |
| Industry | `industry.md` | company_overview (sector, industry, description, employees), key_ratios (margins, beta) |

## Step 4: Run Munger Inversion Agent

After all 6 complete, spawn the Munger Inversion agent with:
- Its prompt from `munger_inversion.md`
- A summary of ALL 6 specialist reports (scores and key findings)

The Munger agent's job is to try to DESTROY the investment thesis.

## Step 5: Run Warren Synthesizer

After Munger completes, spawn the Warren Synthesizer with:
- Its prompt from `warren_synthesizer.md`
- All 6 specialist scores and key findings
- The Munger inversion report
- Key financial metrics from company_overview

## Step 6: Save and Present

1. Save the final memo to `output/{TICKER}_memo_{DATE}.md`
2. Present the full memo to the user

## Important Notes

- Use real financial data from the data fetcher — never fabricate numbers
- If yfinance rate-limits, wait 10 seconds and retry once
- Each specialist agent should be spawned with the Agent tool
- The system works best for US-listed equities with several years of history
- For very recent IPOs with limited history, warn the user
