"""
exercises.py
Exercise registry — Durham Business School · MSc Quantitative Finance
SQL Tutor by Sitraka Forler

Modules are organised by analytical progression:
  Module I   — Market Data & Trade Ledgers
  Module II  — Risk Metrics & Market Microstructure
  Module III — Alpha Research & Signal Generation
  Module IV  — Macroeconomic Intelligence & Econometrics
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Literal

import pandas as pd

GradeFunc = Callable[[pd.DataFrame, pd.DataFrame], tuple[bool, str]]

# Difficulty tiers mirror buy-side / sell-side seniority levels.
DifficultyTier = Literal["Analyst", "Associate", "Quant"]

TIER_ICON: dict[str, str] = {
    "Analyst":   "🔵",
    "Associate": "🟠",
    "Quant":     "🔴",
}
TIER_COLOUR: dict[str, str] = {
    "Analyst":   "cyan",
    "Associate": "yellow",
    "Quant":     "red",
}


@dataclass(frozen=True)
class Exercise:
    id: str
    module: str          # e.g. "I · Market Data & Trade Ledgers"
    module_order: int    # 1, 2, 3, 4 — controls sidebar grouping
    title: str
    tier: DifficultyTier
    topic: str
    finance_context: str   # economic theory & why this query exists on a trading floor
    career_relevance: str  # job titles, firms, certifications, salary context
    description: str       # step-by-step task shown to the student
    schema_hint: str
    learning_objective: str   # The SQL skill this exercise teaches (1-2 sentences)
    common_mistake: str       # The most frequent error students make on this exercise
    key_takeaway: str         # The one thing to remember after solving this
    hint_1: str
    hint_2: str
    solution_query: str
    validation_mode: Literal["exact", "row_count", "columns", "custom"]
    custom_validator: GradeFunc | None = field(
        default=None, compare=False, hash=False
    )


# ─────────────────────────────────────────────────────────────────────────────
# MODULE I — Market Data & Trade Ledgers
# ─────────────────────────────────────────────────────────────────────────────

_MOD1 = "I · Market Data & Trade Ledgers"

EXERCISES: list[Exercise] = [

    Exercise(
        id="M1E1",
        module=_MOD1,
        module_order=1,
        title="End-of-Day Price Snapshot",
        tier="Analyst",
        topic="SELECT · WHERE · ORDER BY · LIMIT",
        finance_context=(
            "OHLCV (Open-High-Low-Close-Volume) records are the atomic unit of market "
            "data stored in every financial time-series database, from Bloomberg's "
            "B-PIPE feed to a hedge fund's internal Kdb+ tick store. The closing price "
            "is the reference used by fund administrators to compute Net Asset Value "
            "(NAV) daily — the legal valuation point for all UCITS and OEIC funds "
            "regulated under MiFID II. Any error in the closing price propagates "
            "directly into NAV, investor unit prices, and performance fees."
        ),
        career_relevance=(
            "ROLES:  Junior Equity Research Analyst · Portfolio Administrator · "
            "Fund Accountant · Data Engineer (Finance)\n\n"
            "FIRMS:  Asset managers (BlackRock, Vanguard, Fidelity) · Prime brokers "
            "(Goldman Sachs PB, Morgan Stanley) · Fund administrators (SS&C, Broadridge)\n\n"
            "WHY IT MATTERS:  On Day 1 at any fund or bank, graduates query OHLCV "
            "databases. Bloomberg Terminal fluency + SQL on internal databases is the "
            "core tool of a research or operations analyst. Graduate roles in fund "
            "administration start at £35–45k in London; equity research analysts at "
            "bulge brackets at £55–75k.\n\n"
            "CERTIFICATIONS:  CFA Level 1 (portfolio performance measurement) · "
            "Bloomberg Market Concepts (BMC) certification"
        ),
        description=(
            "Your equity research desk needs the 10 most recent end-of-day closing\n"
            "prices for Apple Inc. (AAPL) before this morning's investment committee.\n\n"
            "Return: ticker, trade_date, close_price\n"
            "Order:  newest first (DESC)\n"
            "Limit:  10 rows"
        ),
        schema_hint="equity_prices(ticker, trade_date, close_price)",
        learning_objective="Retrieve and sort time-series financial data with SELECT, WHERE, ORDER BY, and LIMIT — the foundational four-clause query pattern used in every financial database.",
        common_mistake="Omitting ORDER BY when fetching 'recent' data. Without ORDER BY trade_date DESC, SQL makes no guarantee about row ordering — you may silently receive arbitrary rows instead of the latest ones. In a risk system, this would report yesterday's positions as today's.",
        key_takeaway="Always use ORDER BY on a date/timestamp column when fetching 'latest' records. In financial databases, row insertion order never equals chronological order.",
        hint_1="Filter with WHERE ticker = 'AAPL'. Use ORDER BY trade_date DESC.",
        hint_2="Append LIMIT 10 after the ORDER BY clause.",
        solution_query="""
SELECT
    ticker,
    trade_date,
    close_price
FROM equity_prices
WHERE ticker = 'AAPL'
ORDER BY trade_date DESC
LIMIT 10;
""",
        validation_mode="exact",
    ),

    Exercise(
        id="M1E2",
        module=_MOD1,
        module_order=1,
        title="Gross Notional Exposure by Desk",
        tier="Analyst",
        topic="GROUP BY · SUM · COUNT · Notional",
        finance_context=(
            "Gross notional (Σ quantity × price) is the foundational risk measure "
            "reviewed by a trading risk committee every morning. Under Basel III and "
            "its successor FRTB (Fundamental Review of the Trading Book), banks must "
            "monitor notional exposure by business line against pre-approved limits. "
            "Breaching a notional limit triggers an automated position alert and may "
            "require the desk to unwind trades before end of day. This query directly "
            "replicates the 'position limit dashboard' seen in every bank's risk "
            "management system (Murex, Calypso, Sophis)."
        ),
        career_relevance=(
            "ROLES:  Market Risk Analyst · Desk Risk Manager · Middle Office Analyst "
            "· Regulatory Reporting Analyst\n\n"
            "FIRMS:  Investment banks (JPMorgan, Barclays, BNP Paribas, Deutsche Bank) "
            "· Commodity trading houses (Trafigura, Vitol) · Clearing houses (LCH, CME)\n\n"
            "WHY IT MATTERS:  Basel III / FRTB is the dominant regulatory framework "
            "for bank capital requirements. Analysts who can query trading data to "
            "produce risk reports are in high demand. A Market Risk Analyst at a Tier-1 "
            "bank earns £50–70k in London; VP-level roles £90–130k.\n\n"
            "CERTIFICATIONS:  FRM (Financial Risk Manager, GARP) · PRM (Professional "
            "Risk Manager) · CFA Level 2 (risk management)"
        ),
        description=(
            "The Head of Trading needs a desk-level gross notional exposure report\n"
            "for the daily risk committee (both BUY and SELL sides combined).\n\n"
            "For each desk compute:\n"
            "  • trade_count    — total number of executed trades\n"
            "  • total_notional — Σ (quantity × price), rounded to 2 d.p.\n\n"
            "Return: desk, trade_count, total_notional\n"
            "Order by total_notional DESC (largest exposure first)"
        ),
        schema_hint="trade_ledger(trade_id, ticker, trade_date, side, quantity, price, desk, trader_id, settled)",
        learning_objective="Aggregate financial metrics by group using GROUP BY with SUM and COUNT — the engine behind every risk dashboard, P&L report, and exposure summary.",
        common_mistake="Forgetting that every non-aggregated column in SELECT must appear in GROUP BY. Mixing raw columns with aggregate functions without GROUP BY causes a runtime error in PostgreSQL and silent wrong results in some databases.",
        key_takeaway="Notional = quantity × price is the most common financial aggregation. ROUND() monetary columns to 2 decimal places — floating-point drift in unrounded figures causes audit failures.",
        hint_1="Notional per trade = quantity * price. Aggregate with COUNT(*) and SUM(), GROUP BY desk.",
        hint_2="ROUND(SUM(quantity * price), 2) AS total_notional — ORDER BY total_notional DESC.",
        solution_query="""
SELECT
    desk,
    COUNT(*)                         AS trade_count,
    ROUND(SUM(quantity * price), 2)  AS total_notional
FROM trade_ledger
GROUP BY desk
ORDER BY total_notional DESC;
""",
        validation_mode="exact",
    ),

    Exercise(
        id="M1E3",
        module=_MOD1,
        module_order=1,
        title="T+2 Settlement Failure Detection",
        tier="Associate",
        topic="WHERE · Boolean Filters · Derived Columns",
        finance_context=(
            "Under standard equity market conventions, trades settle T+2 (trade date "
            "plus two business days). The EU's Central Securities Depositories "
            "Regulation (CSDR, 2022) and the US SEC Rule 15c6-1 mandate this standard. "
            "Unsettled high-value trades above $500,000 trigger a mandatory fail notice "
            "to the DTCC (US) or Euroclear/Clearstream (Europe) and may incur cash "
            "penalties of up to 1bp per day. In 2022, CSDR fines alone exceeded "
            "€100M across European markets. The operations desk runs this filter every "
            "morning before the settlement cut-off (typically 15:00 CET)."
        ),
        career_relevance=(
            "ROLES:  Operations Analyst · Trade Settlement Specialist · Post-Trade "
            "Analyst · Client Onboarding Analyst\n\n"
            "FIRMS:  Custodian banks (State Street, BNY Mellon, HSBC Securities Services) "
            "· CCPs / CSDs (LCH, DTCC, Euroclear, Clearstream) · Prime brokers\n\n"
            "WHY IT MATTERS:  Post-trade operations is a large and growing function "
            "under CSDR and T+1 settlement push (the US moved to T+1 in May 2024; "
            "Europe is planning the same). Operations Analysts with SQL skills are "
            "significantly more productive — automating fail detection that previously "
            "required hours of manual spreadsheet work. Starting salaries: £40–55k.\n\n"
            "CERTIFICATIONS:  CISI (Chartered Institute for Securities & Investment) "
            "· IOC (Investment Operations Certificate)"
        ),
        description=(
            "Identify all trades that have NOT settled (settled = FALSE)\n"
            "where gross notional exceeds $500,000.\n\n"
            "These represent potential T+2 settlement failures requiring\n"
            "immediate escalation to the operations desk and the CSD.\n\n"
            "Return: trade_id, ticker, trade_date, desk, notional\n"
            "Order by notional DESC (most critical fails first)"
        ),
        schema_hint="trade_ledger(trade_id, ticker, trade_date, side, quantity, price, desk, settled)",
        learning_objective="Filter rows using compound boolean conditions and define derived monetary columns as aliases — the building blocks of operational risk queries.",
        common_mistake="Writing settled != TRUE instead of settled = FALSE. While logically equivalent for non-NULL booleans, settled = FALSE is the idiomatic form used in financial system audits and is safe if NULL values are possible (NULL != TRUE evaluates to NULL, silently dropping the row).",
        key_takeaway="Settlement failures are a regulated operational risk. SQL automates fail-detection that previously required hours of manual spreadsheet triage. Under CSDR, every fail above €1M generates a mandatory penalty report.",
        hint_1="Filter with WHERE settled = FALSE AND (quantity * price) > 500000.",
        hint_2="Define notional as a computed column alias in SELECT. You can ORDER BY that alias directly.",
        solution_query="""
SELECT
    trade_id,
    ticker,
    trade_date,
    desk,
    ROUND(quantity * price, 2) AS notional
FROM trade_ledger
WHERE settled = FALSE
  AND quantity * price > 500000
ORDER BY notional DESC;
""",
        validation_mode="exact",
    ),

    Exercise(
        id="M1E4",
        module=_MOD1,
        module_order=1,
        title="Point-in-Time Macro Data Join",
        tier="Quant",
        topic="Correlated Subquery · PIT Join · Look-Ahead Bias Prevention",
        finance_context=(
            "Look-ahead bias is the most common and most damaging error in quantitative "
            "strategy backtesting. ISM Manufacturing data is released with a ~30-day "
            "publication lag: January's reading is published in the first week of "
            "February. A naive date-merge assigns each trading day the current month's "
            "ISM value — data that was not available to any market participant on that "
            "date. This produces 'paper alpha': strategies that appear profitable in "
            "backtests but fail immediately in live trading because the information "
            "set is not realistically achievable. The Point-in-Time (PIT) join is the "
            "industry standard, used by AQR, Two Sigma, and every major quant fund."
        ),
        career_relevance=(
            "ROLES:  Quantitative Researcher · Systematic Strategy Developer · "
            "Data Engineer (Quant Finance) · Research Scientist\n\n"
            "FIRMS:  Quant hedge funds (AQR, Two Sigma, Man Group AHL, Winton) · "
            "Sell-side quant research (Goldman Sachs GSAM, JPMorgan Quantitative Research) "
            "· Data vendors (Refinitiv, Bloomberg, FactSet)\n\n"
            "WHY IT MATTERS:  Institutional allocators (pension funds, endowments) "
            "specifically audit backtests for look-ahead bias before allocating capital. "
            "A fund that cannot demonstrate PIT-clean signals will fail due diligence "
            "regardless of its Sharpe Ratio. Quant researchers at hedge funds earn "
            "£100–300k base + significant bonus.\n\n"
            "CERTIFICATIONS:  CQF (Certificate in Quantitative Finance) · "
            "CMT (Chartered Market Technician) · CFA Level 3 (portfolio management)"
        ),
        description=(
            "Build a PIT-correct daily dataset: for each SPY trading day in 2022,\n"
            "attach the most recent ISM Manufacturing reading already published\n"
            "ON OR BEFORE that trade_date.\n\n"
            "A naive LEFT JOIN on month introduces look-ahead bias — a strategy\n"
            "built on this would 'know the future' and fail in live trading.\n\n"
            "Return: trade_date, close_price, macro_value\n"
            "Filter: year 2022 · Order by trade_date · Limit 20"
        ),
        schema_hint=(
            "equity_prices(ticker, trade_date, close_price)\n"
            "macro_indicators(release_date, indicator_name, value)"
        ),
        learning_objective="Prevent look-ahead bias by implementing a point-in-time (PIT) correlated subquery — the single most important SQL pattern in quantitative finance backtesting.",
        common_mistake="Joining macro data ON DATE_TRUNC('month', trade_date) = DATE_TRUNC('month', release_date). This assigns the current month's macro release to all days in that month, including days before it was published — the definition of look-ahead bias. Backtests built this way produce 'paper alpha' that evaporates immediately in live trading.",
        key_takeaway="The PIT pattern is: (SELECT value WHERE release_date <= trade_date ORDER BY release_date DESC LIMIT 1). It ensures each row only uses information that was publicly available at that exact moment. This is non-negotiable for investment-grade signal research.",
        hint_1="Use a scalar correlated subquery in SELECT: (SELECT value FROM macro_indicators WHERE indicator_name='ISM_Manufacturing' AND release_date <= ep.trade_date ORDER BY release_date DESC LIMIT 1)",
        hint_2="Wrap in FROM equity_prices ep WHERE ep.ticker='SPY' AND EXTRACT(YEAR FROM ep.trade_date)=2022 ORDER BY ep.trade_date LIMIT 20.",
        solution_query="""
SELECT
    ep.trade_date,
    ep.close_price,
    (
        SELECT mi.value
        FROM macro_indicators mi
        WHERE mi.indicator_name = 'ISM_Manufacturing'
          AND mi.release_date   <= ep.trade_date
        ORDER BY mi.release_date DESC
        LIMIT 1
    ) AS macro_value
FROM equity_prices ep
WHERE ep.ticker = 'SPY'
  AND EXTRACT(YEAR FROM ep.trade_date) = 2022
ORDER BY ep.trade_date
LIMIT 20;
""",
        validation_mode="exact",
    ),


    # ─────────────────────────────────────────────────────────────────────────
    # MODULE II — Risk Metrics & Market Microstructure
    # ─────────────────────────────────────────────────────────────────────────

    Exercise(
        id="M2E1",
        module="II · Risk Metrics & Market Microstructure",
        module_order=2,
        title="Trend Filter: 20-Day SMA",
        tier="Analyst",
        topic="Window Function · AVG OVER · ROWS BETWEEN",
        finance_context=(
            "The 20-day Simple Moving Average (SMA-20) is one of the most widely used "
            "trend filters in systematic equity strategies. Trend-following CTAs "
            "(Commodity Trading Advisors) such as Man AHL, Winton, and Campbell manage "
            "over $300bn using SMA-based regime filters. When price crosses above its "
            "SMA-20, the asset is classified as 'in uptrend'; below signals a "
            "'downtrend'. Importantly, the ROWS BETWEEN frame is mandatory for "
            "financial time-series: RANGE BETWEEN uses calendar-day distance on the "
            "ORDER BY column, which silently computes incorrect windows during market "
            "closures (holidays, trading halts)."
        ),
        career_relevance=(
            "ROLES:  Systematic Trader · Quantitative Strategist · CTA Research Analyst "
            "· Technical Analyst · Algorithmic Trading Developer\n\n"
            "FIRMS:  CTAs (Man AHL, Winton, Campbell & Co, Aspect Capital) · "
            "Prop trading firms (Optiver, Jane Street, IMC) · Systematic hedge funds\n\n"
            "WHY IT MATTERS:  Trend-following is one of the oldest and most persistent "
            "risk premia in financial markets (Moskowitz, Ooi & Pedersen, 2012). "
            "Systematic traders who can compute and backtest trend signals in SQL earn "
            "£80–150k at mid-sized CTAs; senior PMs at large CTAs earn £500k+.\n\n"
            "CERTIFICATIONS:  CMT (Chartered Market Technician) · CQF · "
            "CFA Level 2 (equity valuation and technical analysis)"
        ),
        description=(
            "Compute the 20-trading-day SMA of MSFT closing prices.\n"
            "Use a window function only — no self-joins or subqueries.\n\n"
            "  SMA₂₀(t) = (1/20) · Σ close_price from t−19 to t\n\n"
            "Return: trade_date, close_price, sma_20\n"
            "Exclude rows with insufficient history (first 19 bars).\n"
            "Order by trade_date ASC · Limit 30"
        ),
        schema_hint="equity_prices(ticker, trade_date, close_price)",
        learning_objective="Use AVG() OVER with ROWS BETWEEN to compute a rolling moving average without self-joins — and understand why ROWS vs RANGE matters critically for financial data.",
        common_mistake="Using RANGE BETWEEN 19 PRECEDING instead of ROWS BETWEEN 19 PRECEDING. RANGE measures distance in the ORDER BY column value — for DATE columns, this is calendar days, not trading days. A stock with a 3-day trading halt gives a 23-calendar-day window instead of 20 trading days. Silent, undetectable, wrong.",
        key_takeaway="ROWS BETWEEN counts physical rows in the result set. RANGE BETWEEN counts value-distance in the ORDER BY column. For financial time-series, ROWS BETWEEN is almost always the correct choice.",
        hint_1="AVG(close_price) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW)",
        hint_2="Wrap in a CTE: WITH base AS (...) SELECT ... FROM base WHERE sma_20 IS NOT NULL ORDER BY trade_date LIMIT 30.",
        solution_query="""
WITH base AS (
    SELECT
        trade_date,
        close_price,
        AVG(close_price) OVER (
            PARTITION BY ticker
            ORDER BY trade_date
            ROWS BETWEEN 19 PRECEDING AND CURRENT ROW
        ) AS sma_20
    FROM equity_prices
    WHERE ticker = 'MSFT'
)
SELECT
    trade_date,
    ROUND(close_price, 2) AS close_price,
    ROUND(sma_20,       2) AS sma_20
FROM base
WHERE sma_20 IS NOT NULL
ORDER BY trade_date
LIMIT 30;
""",
        validation_mode="exact",
    ),

    Exercise(
        id="M2E2",
        module="II · Risk Metrics & Market Microstructure",
        module_order=2,
        title="Annualised Realised Volatility",
        tier="Associate",
        topic="Log Returns · STDDEV_POP OVER · Annualisation (×√252)",
        finance_context=(
            "Realised volatility (σᵣ) is the empirical standard deviation of log-returns "
            "over a rolling window, scaled to annual frequency by multiplying by √252 "
            "(trading days per year). Log-returns are preferred over simple returns "
            "because they are time-additive — the log-return over 2 days equals the "
            "sum of the two daily log-returns — and they better satisfy the normality "
            "assumption underlying Black-Scholes pricing. Options desks (vol traders) "
            "compare realised vol against implied vol (priced into options): "
            "σ_implied > σ_realised → sell volatility; σ_implied < σ_realised → buy. "
            "This 'vol risk premium' is one of the most consistently harvested factors "
            "in derivatives markets."
        ),
        career_relevance=(
            "ROLES:  Volatility Trader · Options Structurer · Risk Model Quantitative "
            "Analyst · Derivatives Pricing Analyst · Vol Surface Quant\n\n"
            "FIRMS:  Options market-makers (Citadel Securities, Optiver, Jane Street, "
            "IMC Trading) · Vol funds (36 South, Capstone, Parallax) · "
            "Risk platforms (MSCI RiskMetrics, Bloomberg PORT)\n\n"
            "WHY IT MATTERS:  The vol risk premium is estimated to generate ~3-5% p.a. "
            "consistently (Bakshi & Kapadia, 2003). Derivatives desks at Goldman Sachs "
            "and JPMorgan run realised vol computations like this on thousands of "
            "underlyings daily. Vol traders at market-making firms earn £150–400k.\n\n"
            "CERTIFICATIONS:  CFA Level 2 (derivatives) · CQF (volatility modelling "
            "module) · FRM Part 2 (market risk)"
        ),
        description=(
            "Compute annualised 20-day realised volatility for ALL 5 tickers.\n\n"
            "  rₜ     = ln(Pₜ / Pₜ₋₁)           ← log return\n"
            "  σ̂₂₀   = STDDEV_POP(r) × √252    ← annualised vol\n\n"
            "CTE 1 — log_returns:  compute rₜ using LAG()\n"
            "CTE 2 — vol_calc:     rolling 20-day STDDEV_POP × SQRT(252)\n\n"
            "Return: ticker, trade_date, close_price, realised_vol_ann\n"
            "Filter: 2023 only · exclude NULL rows · Order by ticker, trade_date · Limit 40"
        ),
        schema_hint="equity_prices(ticker, trade_date, close_price)",
        learning_objective="Compute log-returns with LAG() and calculate annualised realised volatility with STDDEV_POP() OVER — the foundation of options pricing and VaR models.",
        common_mistake="Using simple returns (Pₜ/Pₜ₋₁ − 1) instead of log-returns LN(Pₜ/Pₜ₋₁). Simple returns are not time-additive: the 2-day simple return ≠ sum of 2 daily simple returns. Log-returns are, which is why they underlie Black-Scholes, GARCH, and all parametric risk models.",
        key_takeaway="Log-returns are time-additive: r_2d = r_d1 + r_d2. Annualise by multiplying daily vol by √252 (trading days/year), not √365. This √252 scaling is universal across all financial institutions.",
        hint_1="LAG(close_price) OVER (PARTITION BY ticker ORDER BY trade_date) gives Pₜ₋₁.",
        hint_2="STDDEV_POP(log_return) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) * SQRT(252)",
        solution_query="""
WITH log_returns AS (
    SELECT
        ticker,
        trade_date,
        close_price,
        LN(close_price / LAG(close_price) OVER (
            PARTITION BY ticker ORDER BY trade_date
        )) AS log_return
    FROM equity_prices
),
vol_calc AS (
    SELECT
        ticker,
        trade_date,
        close_price,
        STDDEV_POP(log_return) OVER (
            PARTITION BY ticker
            ORDER BY trade_date
            ROWS BETWEEN 19 PRECEDING AND CURRENT ROW
        ) * SQRT(252) AS realised_vol_ann
    FROM log_returns
    WHERE log_return IS NOT NULL
)
SELECT
    ticker,
    trade_date,
    ROUND(close_price,       2) AS close_price,
    ROUND(realised_vol_ann,  4) AS realised_vol_ann
FROM vol_calc
WHERE EXTRACT(YEAR FROM trade_date) = 2023
  AND realised_vol_ann IS NOT NULL
ORDER BY ticker, trade_date
LIMIT 40;
""",
        validation_mode="exact",
    ),

    Exercise(
        id="M2E3",
        module="II · Risk Metrics & Market Microstructure",
        module_order=2,
        title="Maximum Drawdown — 2022 Rate Shock",
        tier="Associate",
        topic="MAX OVER · Peak-to-Trough Drawdown · Stress Testing",
        finance_context=(
            "Maximum Drawdown (MDD) measures the largest peak-to-trough decline in an "
            "asset's cumulative value: MDD = min{(Vₜ − max_{s≤t} Vₛ) / max_{s≤t} Vₛ}. "
            "Under Basel III ICAAP and the PRA / ECB stress-test frameworks, banks must "
            "report portfolio MDD under historical shock scenarios (2008 GFC, 2020 "
            "COVID, 2022 rate shock). In 2022, the Federal Reserve raised rates 425bp — "
            "the fastest hiking cycle since 1981 — causing financial stocks to fall "
            "sharply from their 52-week highs. JPMorgan (JPM) fell ~30% peak-to-trough, "
            "illustrating how MDD differs from annualised volatility as a risk measure."
        ),
        career_relevance=(
            "ROLES:  Market Risk Officer · Portfolio Risk Manager · Stress Testing "
            "Analyst · ICAAP/ILAAP Analyst · Regulatory Capital Analyst\n\n"
            "FIRMS:  Systemic banks (HSBC, Barclays, Deutsche Bank) · Insurance "
            "(under Solvency II) · Central banks (BoE, ECB, Fed stress tests) · "
            "Hedge fund risk teams\n\n"
            "WHY IT MATTERS:  MDD is the primary risk metric used in institutional "
            "due diligence by allocators (endowments, pension funds, sovereign wealth "
            "funds). A fund with a 30% MDD requires a 43% subsequent gain just to break "
            "even. Risk officers managing £10bn+ portfolios earn £150–300k base. "
            "ICAAP/stress testing roles at major banks earn £60–100k at analyst level.\n\n"
            "CERTIFICATIONS:  FRM (Financial Risk Manager) · PRM · "
            "CFA Level 3 (risk management and monitoring)"
        ),
        description=(
            "For JPMorgan (JPM) during the 2022 Fed rate-hiking cycle, compute\n"
            "the rolling drawdown from its 252-day (52-week) peak on each bar.\n\n"
            "  high₂₅₂(t) = MAX(close) over prior 252 trading sessions\n"
            "  drawdown(t) = (closeₜ − high₂₅₂) / high₂₅₂  [always ≤ 0]\n\n"
            "Return: ticker, trade_date, close_price, high_252, drawdown_pct\n"
            "Filter: JPM · year 2022 · Order by trade_date"
        ),
        schema_hint="equity_prices(ticker, trade_date, close_price)",
        learning_objective="Track the rolling peak of a price series with MAX() OVER and express the distance from that peak as a drawdown percentage — the standard measure in risk reporting and due diligence.",
        common_mistake="Computing (close - MAX(close)) without dividing by MAX(close), giving absolute dollar drawdown instead of the percentage metric used in every risk report. A $50 drawdown from $100 is catastrophic; from $10,000 it is noise. Percentages make drawdowns comparable across assets and periods.",
        key_takeaway="MDD = (trough − peak) / peak — always a negative percentage. A −30% drawdown requires +43% to recover. Drawdown is asymmetric and more informative than annualised vol for tail-risk assessment.",
        hint_1="MAX(close_price) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 251 PRECEDING AND CURRENT ROW)",
        hint_2="drawdown_pct = ROUND((close_price - high_252) / high_252 * 100, 2) — this will always be ≤ 0.",
        solution_query="""
WITH highs AS (
    SELECT
        ticker,
        trade_date,
        close_price,
        MAX(close_price) OVER (
            PARTITION BY ticker
            ORDER BY trade_date
            ROWS BETWEEN 251 PRECEDING AND CURRENT ROW
        ) AS high_252
    FROM equity_prices
)
SELECT
    ticker,
    trade_date,
    ROUND(close_price, 2) AS close_price,
    ROUND(high_252,    2) AS high_252,
    ROUND((close_price - high_252) / high_252 * 100, 2) AS drawdown_pct
FROM highs
WHERE ticker = 'JPM'
  AND EXTRACT(YEAR FROM trade_date) = 2022
ORDER BY trade_date;
""",
        validation_mode="exact",
    ),

    Exercise(
        id="M2E4",
        module="II · Risk Metrics & Market Microstructure",
        module_order=2,
        title="Trader Performance Attribution",
        tier="Associate",
        topic="RANK() · PARTITION BY Desk · HAVING",
        finance_context=(
            "Performance attribution isolates each trader's contribution relative to "
            "their own peer group, removing inter-desk size differences. RANK() "
            "partitioned by desk is the SQL equivalent of a peer-normalised Information "
            "Ratio: comparing each person against traders facing similar mandates and "
            "market access. This matters because a Quant desk trader and an Equities-EU "
            "trader operate in entirely different liquidity and volatility environments. "
            "Annual bonus allocation models at major investment banks use exactly this "
            "relative ranking methodology, combined with P&L per unit of VaR."
        ),
        career_relevance=(
            "ROLES:  Performance Attribution Analyst · Compensation Analyst · "
            "Head of Trading Analytics · COO / CFO Office Analyst\n\n"
            "FIRMS:  Investment banks (bonus analytics teams) · Hedge funds "
            "(portfolio attribution, Citadel, Millennium, Point72) · "
            "Consulting (McKinsey Financial Services, Oliver Wyman)\n\n"
            "WHY IT MATTERS:  Performance attribution is a multi-billion-dollar "
            "industry (Bloomberg PORT, FactSet, Axioma all sell attribution products). "
            "Analysts who can build custom attribution models in SQL are highly valued "
            "in COO / strategy functions. This skill also underlies the GIPS "
            "(Global Investment Performance Standards) compliance reporting that "
            "asset managers use to market their track record to institutional investors.\n\n"
            "CERTIFICATIONS:  CFA (GIPS standards, CFA Level 3) · CIPM "
            "(Certificate in Investment Performance Measurement, CFA Institute)"
        ),
        description=(
            "Rank traders within each desk by gross BUY-side notional.\n"
            "Include only desks with more than 2 active traders\n"
            "(peer comparison requires minimum group size).\n\n"
            "  rank_in_desk = 1 → highest notional within that desk\n\n"
            "Return: desk, trader_id, total_notional, rank_in_desk\n"
            "Order by desk ASC, rank_in_desk ASC"
        ),
        schema_hint="trade_ledger(trader_id, desk, side, quantity, price)",
        learning_objective="Use RANK() OVER (PARTITION BY ...) to generate within-group rankings — the SQL pattern behind performance attribution, bonus allocation, and peer benchmarking.",
        common_mistake="Confusing RANK() and DENSE_RANK(). With a tie at rank 2: RANK() produces 1, 2, 2, 4 (gap after tie); DENSE_RANK() produces 1, 2, 2, 3 (no gap). For bonus allocation tables, RANK() gaps confuse recipients who ask 'where did rank 3 go?'. Use DENSE_RANK() when gaps are undesirable.",
        key_takeaway="PARTITION BY in window functions resets the computation per group without collapsing rows. Think of it as GROUP BY that keeps all rows — essential for within-peer-group analysis like desk-level trader rankings.",
        hint_1="CTE step 1: GROUP BY desk, trader_id WHERE side='BUY' → SUM(quantity*price). Step 2: RANK() OVER (PARTITION BY desk ORDER BY total_notional DESC).",
        hint_2="Filter desks: WHERE desk IN (SELECT desk FROM desk_totals GROUP BY desk HAVING COUNT(DISTINCT trader_id) > 2).",
        solution_query="""
WITH desk_totals AS (
    SELECT
        desk,
        trader_id,
        ROUND(SUM(quantity * price), 2) AS total_notional
    FROM trade_ledger
    WHERE side = 'BUY'
    GROUP BY desk, trader_id
),
ranked AS (
    SELECT
        desk,
        trader_id,
        total_notional,
        RANK() OVER (PARTITION BY desk ORDER BY total_notional DESC) AS rank_in_desk
    FROM desk_totals
)
SELECT r.*
FROM ranked r
WHERE r.desk IN (
    SELECT desk
    FROM desk_totals
    GROUP BY desk
    HAVING COUNT(DISTINCT trader_id) > 2
)
ORDER BY desk, rank_in_desk;
""",
        validation_mode="exact",
    ),


    # ─────────────────────────────────────────────────────────────────────────
    # MODULE III — Alpha Research & Signal Generation
    # ─────────────────────────────────────────────────────────────────────────

    Exercise(
        id="M3E1",
        module="III · Alpha Research & Signal Generation",
        module_order=3,
        title="RSI-14 Momentum Oscillator",
        tier="Quant",
        topic="Multi-step CTE · Wilder Smoothed Average · RSI Formula",
        finance_context=(
            "The Relative Strength Index (RSI), introduced by J. Welles Wilder in "
            "'New Concepts in Technical Trading Systems' (1978), measures the velocity "
            "of price changes on a bounded 0–100 scale. RSI < 30 conventionally signals "
            "oversold conditions (potential undervaluation); RSI > 70 signals overbought. "
            "Academic research (Jegadeesh & Titman, 1993; AQR momentum papers) confirms "
            "that momentum oscillators carry statistically significant predictive power "
            "over 1–12 month horizons. Computing RSI in SQL — rather than pandas — "
            "ensures the signal can be generated server-side in a data warehouse, "
            "avoiding the overhead of loading full price histories into Python."
        ),
        career_relevance=(
            "ROLES:  Systematic Trading Developer · Quantitative Research Engineer · "
            "Alpha Signal Researcher · Fintech Quant Developer\n\n"
            "FIRMS:  Quant hedge funds (Renaissance Technologies, DE Shaw, Citadel) · "
            "Fintech trading platforms (Interactive Brokers, eToro, Revolut) · "
            "Systematic equity funds (AQR, Dimensional, LSV Asset Management)\n\n"
            "WHY IT MATTERS:  The CMT (Chartered Market Technician) curriculum covers "
            "RSI as a core indicator. More importantly, being able to implement "
            "technical indicators in pure SQL (without pandas) is a differentiator "
            "in quant researcher interviews. Systematic quant developers at hedge "
            "funds earn £120–250k base; senior researchers £300–600k+.\n\n"
            "CERTIFICATIONS:  CMT (all 3 levels) · CQF · CFA Level 1 "
            "(technical analysis section)"
        ),
        description=(
            "Compute the 14-day RSI for AAPL using only CTEs and window functions.\n\n"
            "  δₜ  = closeₜ − closeₜ₋₁           ← price delta\n"
            "  Uₜ  = MAX(δₜ, 0)                  ← up move\n"
            "  Dₜ  = MAX(−δₜ, 0)                 ← down move\n"
            "  RS  = AVG₁₄(U) / AVG₁₄(D)        ← relative strength\n"
            "  RSI = 100 − 100 / (1 + RS)\n\n"
            "Required CTEs: deltas → gains_losses → averages → SELECT\n\n"
            "Return: trade_date, close_price, rsi_14\n"
            "Filter: row_num ≥ 15 · Order by trade_date · Limit 20"
        ),
        schema_hint="equity_prices(ticker, trade_date, close_price)",
        learning_objective="Chain multiple CTEs to implement a complex multi-step technical indicator (RSI-14) using only window functions — demonstrating that any indicator can be expressed in declarative SQL.",
        common_mistake="Forgetting NULLIF(avg_loss, 0) in the RSI formula. When a stock has 14 consecutive up-sessions, avg_loss = 0, causing a division-by-zero error. The correct handling is: CASE WHEN avg_loss = 0 THEN 100 ELSE 100 - 100/(1 + avg_gain/avg_loss) END.",
        key_takeaway="Complex indicators decompose cleanly into CTE chains: one transformation per step. This is more readable and debuggable than nested subqueries. The pattern: raw data → deltas → gains/losses → averages → formula.",
        hint_1="CTE deltas: use LAG(close_price) OVER (PARTITION BY ticker ORDER BY trade_date). CTE gains_losses: GREATEST(delta, 0) for gains, GREATEST(-delta, 0) for losses.",
        hint_2="AVG(gain) OVER (ORDER BY trade_date ROWS BETWEEN 13 PRECEDING AND CURRENT ROW). Protect against division by zero: NULLIF(avg_loss, 0).",
        solution_query="""
WITH deltas AS (
    SELECT
        trade_date,
        close_price,
        close_price - LAG(close_price) OVER (
            PARTITION BY ticker ORDER BY trade_date
        )                                        AS delta,
        ROW_NUMBER() OVER (
            PARTITION BY ticker ORDER BY trade_date
        )                                        AS rn
    FROM equity_prices
    WHERE ticker = 'AAPL'
),
gains_losses AS (
    SELECT
        trade_date,
        close_price,
        rn,
        GREATEST(delta,  0) AS gain,
        GREATEST(-delta, 0) AS loss
    FROM deltas
    WHERE delta IS NOT NULL
),
averages AS (
    SELECT
        trade_date,
        close_price,
        rn,
        AVG(gain) OVER (
            ORDER BY trade_date
            ROWS BETWEEN 13 PRECEDING AND CURRENT ROW
        ) AS avg_gain,
        AVG(loss) OVER (
            ORDER BY trade_date
            ROWS BETWEEN 13 PRECEDING AND CURRENT ROW
        ) AS avg_loss
    FROM gains_losses
)
SELECT
    trade_date,
    ROUND(close_price, 2) AS close_price,
    ROUND(
        CASE
            WHEN avg_loss = 0 THEN 100.0
            ELSE 100.0 - 100.0 / (1.0 + avg_gain / NULLIF(avg_loss, 0))
        END,
    2) AS rsi_14
FROM averages
WHERE rn >= 15
ORDER BY trade_date
LIMIT 20;
""",
        validation_mode="exact",
    ),

    Exercise(
        id="M3E2",
        module="III · Alpha Research & Signal Generation",
        module_order=3,
        title="Mean-Reversion Entry Signal",
        tier="Quant",
        topic="RSI Crossover · LAG · CASE WHEN · Multi-ticker Signal",
        finance_context=(
            "Mean-reversion strategies exploit the empirical tendency of oversold assets "
            "to recover toward their historical trend — a phenomenon supported by De "
            "Bondt & Thaler's seminal 1985 paper showing long-run reversal in stock "
            "returns. The combined RSI + SMA filter is used by statistical arbitrage "
            "desks: RSI crossing above 30 identifies the recovery bar (not every bar "
            "below 30), while the SMA-20 filter confirms the asset has not yet reverted "
            "to trend. Detecting the exact crossover bar — not a persistent state — is "
            "critical to avoid signal accumulation and excessive transaction costs."
        ),
        career_relevance=(
            "ROLES:  Statistical Arbitrage Researcher · Long/Short Equity PM · "
            "Systematic Equity Analyst · Quant Developer (Alpha Generation)\n\n"
            "FIRMS:  Stat-arb funds (Renaissance Technologies, DE Shaw, Two Sigma) · "
            "Equity L/S hedge funds (Lansdowne, Egerton, Coatue) · "
            "Multi-strategy funds (Citadel, Millennium, Point72)\n\n"
            "WHY IT MATTERS:  Mean-reversion and momentum are the two dominant paradigms "
            "in systematic equity investing. Stat-arb funds managing >$50bn run hundreds "
            "of variants of this signal type. This SQL pattern is the prototyping step "
            "before escalating to ML feature engineering. Researchers at stat-arb "
            "funds earn £200–500k base + significant carried interest.\n\n"
            "CERTIFICATIONS:  CQF (systematic strategies module) · CFA Level 2 "
            "(equity valuation and alternative investments)"
        ),
        description=(
            "Generate a long-entry signal across ALL 5 tickers when:\n"
            "  • RSI-14 crosses ABOVE 30 (prev_rsi < 30 AND current_rsi ≥ 30)\n"
            "  • Close price is still BELOW SMA-20 (mean-reversion setup)\n\n"
            "The crossover bar — not persistent RSI < 30 — avoids stale signals.\n\n"
            "Return: ticker, trade_date, close_price, sma_20, rsi_14, signal_long\n"
            "Show ONLY rows where signal_long = 1\n"
            "Order by trade_date, ticker"
        ),
        schema_hint="equity_prices(ticker, trade_date, close_price)",
        learning_objective="Detect indicator crossover events using LAG() to compare the current and previous period — the correct way to generate one-time entry signals from persistent indicator states.",
        common_mistake="Using WHERE rsi_14 < 30 instead of the crossover condition. This returns every bar where RSI is oversold — a persistent state — creating stale signals that accumulate transaction costs without providing new information. The crossover (LAG < 30 AND current ≥ 30) fires only once per recovery event.",
        key_takeaway="Signal = crossover, not persistence. A stale signal adds zero new information but doubles transaction costs on each new bar. Always use LAG() to detect the exact bar where an indicator crosses a threshold.",
        hint_1="Build full RSI + SMA CTEs for all tickers. Then: LAG(rsi_14) OVER (PARTITION BY ticker ORDER BY trade_date) to detect the < 30 → ≥ 30 crossover.",
        hint_2="Signal CASE WHEN LAG(rsi_14) OVER (...) < 30 AND rsi_14 >= 30 AND close_price < sma_20 THEN 1 ELSE 0 END. Filter WHERE signal_long = 1.",
        solution_query="""
WITH deltas AS (
    SELECT ticker, trade_date, close_price,
        close_price - LAG(close_price) OVER (PARTITION BY ticker ORDER BY trade_date) AS delta,
        ROW_NUMBER() OVER (PARTITION BY ticker ORDER BY trade_date) AS rn
    FROM equity_prices
),
gl AS (
    SELECT ticker, trade_date, close_price, rn,
        GREATEST(delta,  0) AS gain,
        GREATEST(-delta, 0) AS loss
    FROM deltas WHERE delta IS NOT NULL
),
avgs AS (
    SELECT ticker, trade_date, close_price, rn,
        AVG(gain) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 13 PRECEDING AND CURRENT ROW) AS avg_gain,
        AVG(loss) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 13 PRECEDING AND CURRENT ROW) AS avg_loss,
        AVG(close_price) OVER (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) AS sma_20
    FROM gl
),
rsi AS (
    SELECT ticker, trade_date, close_price, rn, sma_20,
        CASE WHEN avg_loss = 0 THEN 100.0
             ELSE 100.0 - 100.0 / (1.0 + avg_gain / NULLIF(avg_loss, 0))
        END AS rsi_14
    FROM avgs WHERE rn >= 20
),
signals AS (
    SELECT ticker, trade_date, close_price, sma_20, rsi_14,
        CASE WHEN LAG(rsi_14) OVER (PARTITION BY ticker ORDER BY trade_date) < 30
              AND rsi_14 >= 30
              AND close_price < sma_20
             THEN 1 ELSE 0
        END AS signal_long
    FROM rsi
)
SELECT ticker, trade_date,
    ROUND(close_price, 2) AS close_price,
    ROUND(sma_20,       2) AS sma_20,
    ROUND(rsi_14,       2) AS rsi_14,
    signal_long
FROM signals
WHERE signal_long = 1
ORDER BY trade_date, ticker;
""",
        validation_mode="row_count",
    ),

    Exercise(
        id="M3E3",
        module="III · Alpha Research & Signal Generation",
        module_order=3,
        title="Portfolio NAV Compounding",
        tier="Quant",
        topic="Recursive CTE · Compound Growth · Net Asset Value",
        finance_context=(
            "Net Asset Value (NAV) is the legal valuation of a fund: NAV = initial "
            "capital × Π(1 + rₜ) across all holding periods. Under UCITS (EU) and "
            "the Investment Company Act (US), fund administrators must compute and "
            "publish NAV daily. The recursive compounding formula is exact — unlike "
            "the approximation (1 + Σrₜ) ≈ Π(1 + rₜ) which breaks down over long "
            "horizons or high-volatility periods. A recursive CTE models this sequential "
            "dependency without loading data into Python, making it suitable for "
            "server-side NAV computation in fund accounting systems (SunGard, "
            "Multifonds, Advent Geneva)."
        ),
        career_relevance=(
            "ROLES:  Fund Accountant · NAV Administrator · Performance Analytics "
            "Developer · Regulatory Reporting Analyst (UCITS, AIFMD)\n\n"
            "FIRMS:  Fund administrators (SS&C GlobeOp, Broadridge, State Street "
            "Fund Admin) · UCITS fund managers · AIFMD-regulated hedge funds · "
            "Third-party administrators (TPAs)\n\n"
            "WHY IT MATTERS:  Daily NAV calculation is a regulated function — any "
            "error is a material breach of UCITS or AIFMD rules and requires immediate "
            "regulator notification (FCA, CSSF in Luxembourg, CBI in Ireland). "
            "Fund administrators employing SQL-literate accountants pay £45–70k "
            "(junior) to £90–130k (manager). This recursive SQL pattern is used "
            "in production at major TPAs.\n\n"
            "CERTIFICATIONS:  IOC (Investment Operations Certificate) · "
            "CAIA (Chartered Alternative Investment Analyst) for hedge fund admin · "
            "CFA Level 1 (time-value of money, portfolio return calculation)"
        ),
        description=(
            "Simulate a £10,000 investment in SPY (S&P 500 ETF) from 2020-01-02,\n"
            "compounding daily returns over the first 30 trading sessions.\n\n"
            "  NAVₜ = NAVₜ₋₁ × (1 + rₜ)\n"
            "  rₜ   = closeₜ / closeₜ₋₁ − 1\n\n"
            "Step 1 — WITH RECURSIVE daily: compute daily_return using LAG(),\n"
            "         add ROW_NUMBER() as rn for the recursive join.\n"
            "Step 2 — compound: base case (rn=1, NAV=10000); recursive step\n"
            "         multiplies prior NAV by (1 + daily_return).\n\n"
            "Return: trade_date, close_price, daily_return, portfolio_value\n"
            "Round portfolio_value to 2 d.p. · First 30 trading days"
        ),
        schema_hint="equity_prices(ticker, trade_date, close_price)",
        learning_objective="Use a recursive CTE to model sequential compounding — a pattern that cannot be expressed with standard set-based SQL aggregation.",
        common_mistake="Placing RECURSIVE on the wrong CTE. Correct syntax: WITH RECURSIVE first_cte AS (...), second_cte AS (...). The RECURSIVE keyword applies to the entire WITH clause, not just the recursive CTE. DuckDB also requires the base case and recursive step to be joined by UNION ALL, not UNION.",
        key_takeaway="Recursive CTEs are the only SQL construct for sequential state — where each row depends on the previous row's output. Applications: NAV compounding, cumulative P&L, loan amortisation, running totals that cannot use SUM() OVER.",
        hint_1="WITH RECURSIVE daily AS (SELECT ..., close_price/LAG(close_price) OVER (ORDER BY trade_date)-1 AS daily_return, ROW_NUMBER() OVER (ORDER BY trade_date) AS rn FROM equity_prices WHERE ticker='SPY')",
        hint_2="Recursive term: ROUND(c.portfolio_value * (1 + COALESCE(d.daily_return, 0)), 2) — join daily d ON d.rn = c.rn + 1 WHERE c.rn < 30.",
        solution_query="""
WITH RECURSIVE daily AS (
    SELECT
        trade_date,
        close_price,
        ROUND(
            close_price / LAG(close_price) OVER (ORDER BY trade_date) - 1,
        6) AS daily_return,
        ROW_NUMBER() OVER (ORDER BY trade_date) AS rn
    FROM equity_prices
    WHERE ticker = 'SPY'
),
compound AS (
    SELECT
        trade_date,
        close_price,
        0.0::DOUBLE AS daily_return,
        10000.0     AS portfolio_value,
        rn
    FROM daily
    WHERE rn = 1

    UNION ALL

    SELECT
        d.trade_date,
        d.close_price,
        d.daily_return,
        ROUND(c.portfolio_value * (1 + COALESCE(d.daily_return, 0)), 2),
        d.rn
    FROM compound c
    JOIN daily d ON d.rn = c.rn + 1
    WHERE c.rn < 30
)
SELECT
    trade_date,
    ROUND(close_price, 2) AS close_price,
    daily_return,
    portfolio_value
FROM compound
ORDER BY trade_date;
""",
        validation_mode="columns",
    ),

    Exercise(
        id="M3E4",
        module="III · Alpha Research & Signal Generation",
        module_order=3,
        title="Cross-Asset Return Correlation",
        tier="Quant",
        topic="CORR() · Self-Join · Covariance Matrix Input",
        finance_context=(
            "Harry Markowitz's 1952 paper 'Portfolio Selection' (Journal of Finance) — "
            "which earned him the 1990 Nobel Prize in Economics — proved that portfolio "
            "risk depends not just on individual asset volatility but on the covariance "
            "structure between assets. The correlation matrix is the normalised form: "
            "ρ(i,j) = Cov(rᵢ,rⱼ) / (σᵢ × σⱼ). ρ < 0.3 indicates diversification "
            "benefit; ρ > 0.8 suggests factor redundancy (assets share the same "
            "underlying risk factor). Every professional portfolio optimiser — BlackRock "
            "Aladdin, MSCI Barra, Axioma — starts with this correlation matrix as its "
            "foundational input."
        ),
        career_relevance=(
            "ROLES:  Portfolio Optimizer · Multi-Asset Risk Quant · Factor Model "
            "Researcher · Risk Systems Developer · Asset Allocation Analyst\n\n"
            "FIRMS:  Multi-asset managers (PIMCO, Bridgewater Associates, BlackRock) · "
            "Risk platforms (BlackRock Aladdin, MSCI, FactSet) · Pension fund CIO "
            "offices (USS, ATP, CalPERS)\n\n"
            "WHY IT MATTERS:  CFA Level 3 requires candidates to construct and "
            "interpret correlation matrices for multi-asset portfolios. In practice, "
            "portfolio optimisation is a $20 trillion industry — every major asset "
            "manager runs mean-variance or risk-parity strategies using this exact "
            "correlation input. Quantitative portfolio researchers at BlackRock or "
            "PIMCO earn £150–400k.\n\n"
            "CERTIFICATIONS:  CFA Level 2 & 3 (portfolio construction) · "
            "FRM Part 2 (market risk, correlation models) · "
            "CAIA Level 2 (alternative portfolio management)"
        ),
        description=(
            "Compute the pairwise Pearson correlation of daily log-returns\n"
            "between all 5 tickers for fiscal year 2022.\n\n"
            "  ρ(i,j) = CORR(log_returnᵢ, log_returnⱼ)\n\n"
            "Output a SYMMETRIC long-format table:\n"
            "  • Include both (A,B) AND (B,A) — exclude self-pairs\n"
            "  • Use UNION ALL for symmetry (compute upper triangle, mirror it)\n\n"
            "Return: ticker_a, ticker_b, correlation\n"
            "Round to 4 d.p. · Order by ticker_a, ticker_b"
        ),
        schema_hint="equity_prices(ticker, trade_date, close_price)",
        learning_objective="Use CORR() as an aggregate function with a self-join to construct a symmetric pairwise correlation matrix — the input to all portfolio optimisation engines.",
        common_mistake="Using a.ticker <= b.ticker instead of a.ticker < b.ticker in the self-join. The <= form includes self-pairs (AAPL, AAPL) which always have ρ = 1.0, polluting the matrix. After UNION ALL for symmetry, you'd also get duplicated rows.",
        key_takeaway="Build the upper triangle with ticker_a < ticker_b, compute CORR(), then UNION ALL with the mirrored lower triangle (swap ticker_a and ticker_b). This gives the full symmetric matrix with exactly N×(N−1) rows for N tickers.",
        hint_1="CTE log_rets: LN(close / LAG(close)) per ticker. Self-join ON trade_date WHERE a.ticker < b.ticker. Use CORR() as the aggregate.",
        hint_2="SELECT ticker_a, ticker_b, corr FROM pairs UNION ALL SELECT ticker_b, ticker_a, corr FROM pairs ORDER BY ticker_a, ticker_b.",
        solution_query="""
WITH log_rets AS (
    SELECT
        ticker,
        trade_date,
        LN(close_price / LAG(close_price) OVER (
            PARTITION BY ticker ORDER BY trade_date
        )) AS log_return
    FROM equity_prices
    WHERE EXTRACT(YEAR FROM trade_date) = 2022
),
pairs AS (
    SELECT
        a.ticker                                     AS ticker_a,
        b.ticker                                     AS ticker_b,
        ROUND(CORR(a.log_return, b.log_return), 4)  AS correlation
    FROM log_rets a
    JOIN log_rets b
      ON  a.trade_date = b.trade_date
      AND a.ticker     < b.ticker
    WHERE a.log_return IS NOT NULL
      AND b.log_return IS NOT NULL
    GROUP BY a.ticker, b.ticker
)
SELECT ticker_a, ticker_b, correlation FROM pairs
UNION ALL
SELECT ticker_b, ticker_a, correlation FROM pairs
ORDER BY ticker_a, ticker_b;
""",
        validation_mode="exact",
    ),


    # ─────────────────────────────────────────────────────────────────────────
    # MODULE IV — Macroeconomic Intelligence & Econometrics
    # Core competency: joining equity data with macro releases, computing
    # CAPM beta, Sharpe Ratio, real returns, and regime-conditional statistics
    # — the analytical toolkit of a macro strategist or multi-asset economist.
    # ─────────────────────────────────────────────────────────────────────────

    Exercise(
        id="M4E1",
        module="IV · Macroeconomic Intelligence & Econometrics",
        module_order=4,
        title="ISM Surprise & Equity Market Reaction",
        tier="Associate",
        topic="Macro Event Study · PIT Join · Regime Labelling",
        finance_context=(
            "Macro surprise — the gap between an indicator's actual release and its "
            "consensus forecast — drives short-term equity returns. This is the "
            "empirical foundation of 'data-dependent' monetary policy: the Federal "
            "Reserve adjusts rates in response to ISM, CPI, and NFP surprises. "
            "The event-study methodology (Fama, Fisher, Jensen & Roll, 1969) measures "
            "abnormal returns around macro announcements. A positive ISM surprise "
            "(actual > prior estimate) signals strengthening manufacturing demand — "
            "historically correlated with positive equity returns in the following "
            "month. This analysis underpins the 'macro overlay' used by global macro "
            "funds and multi-asset portfolio managers."
        ),
        career_relevance=(
            "ROLES:  Macro Strategist · Global Economist · Multi-Asset Portfolio "
            "Manager · Fixed Income / Rates Analyst · Economic Research Analyst\n\n"
            "FIRMS:  Investment bank strategy (Goldman Sachs GIR, JPMorgan Global "
            "Research) · Macro hedge funds (Brevan Howard, Tudor BVI, Caxton) · "
            "Central banks (Bank of England, ECB, Fed — economic research departments) "
            "· Sovereign wealth funds\n\n"
            "WHY IT MATTERS:  Macro strategy reports from Goldman Sachs and JPMorgan "
            "move markets. Economists and strategists producing these reports earn "
            "£90–200k at banks; senior macro PMs at hedge funds earn £500k–£2M. "
            "Central bank economists (BoE, ECB) earn £60–120k with exceptional "
            "research exposure and high policy influence.\n\n"
            "CERTIFICATIONS:  CFA Level 2 (economics, fixed income) · "
            "PhD in Economics (for central bank / academic roles) · "
            "MSc Quantitative Finance (this course!)"
        ),
        description=(
            "For each ISM Manufacturing release, compute:\n"
            "  • The ISM value and its surprise vs prior reading\n"
            "  • The SPY return in the FOLLOWING calendar month\n"
            "  • An economic regime label based on ISM level\n\n"
            "  Regime: ISM ≥ 52 → EXPANSION\n"
            "          ISM ≤ 48 → CONTRACTION\n"
            "          Otherwise → NEUTRAL\n\n"
            "This tests whether ISM surprises predict equity returns (they do!).\n\n"
            "Return: release_month, ism_value, surprise_pct, ism_regime,\n"
            "        spy_return_following_month_pct\n"
            "Order by release_month · Limit 24"
        ),
        schema_hint=(
            "macro_indicators(release_date, indicator_name, value, prior_value, surprise_pct)\n"
            "equity_prices(ticker, trade_date, close_price)"
        ),
        learning_objective="Join macro event data to equity returns using a one-period forward shift to model the market reaction to macro surprises — the event-study methodology of empirical finance.",
        common_mistake="Joining ISM release month to the same equity return month. Markets price macro data immediately at release; the equity return impact is measured in the FOLLOWING month. ON sr.month_start = release_month encodes simultaneous causality — which is economically wrong.",
        key_takeaway="Macro event studies use a forward shift: equity return in month t+1 is the outcome variable for ISM release in month t. The JOIN ON month_start = release_month + INTERVAL '1 month' encodes the correct economic timing.",
        hint_1="CTE spy_monthly: GROUP BY DATE_TRUNC month, use MAX_BY(close_price, trade_date) for end-of-month price. CTE spy_returns: LAG() over month_start for monthly return.",
        hint_2="Join ism_releases to spy_returns ON sr.month_start = CAST(ir.release_month + INTERVAL '1 month' AS DATE) to get the NEXT month's equity return after the macro release.",
        solution_query="""
WITH spy_monthly AS (
    SELECT
        CAST(DATE_TRUNC('month', trade_date) AS DATE)  AS month_start,
        MAX_BY(close_price, trade_date)                AS eom_close
    FROM equity_prices
    WHERE ticker = 'SPY'
    GROUP BY CAST(DATE_TRUNC('month', trade_date) AS DATE)
),
spy_returns AS (
    SELECT
        month_start,
        ROUND(eom_close / LAG(eom_close) OVER (ORDER BY month_start) - 1, 4)
            AS monthly_return
    FROM spy_monthly
),
ism_releases AS (
    SELECT
        CAST(DATE_TRUNC('month', release_date) AS DATE)  AS release_month,
        ROUND(value, 1)                                  AS ism_value,
        ROUND(surprise_pct, 2)                           AS surprise_pct,
        CASE
            WHEN value >= 52 THEN 'EXPANSION'
            WHEN value <= 48 THEN 'CONTRACTION'
            ELSE 'NEUTRAL'
        END                                              AS ism_regime
    FROM macro_indicators
    WHERE indicator_name = 'ISM_Manufacturing'
)
SELECT
    ir.release_month,
    ir.ism_value,
    ir.surprise_pct,
    ir.ism_regime,
    ROUND(sr.monthly_return * 100, 2) AS spy_return_following_month_pct
FROM ism_releases ir
JOIN spy_returns sr
  ON sr.month_start = CAST(ir.release_month + INTERVAL '1 month' AS DATE)
WHERE sr.monthly_return IS NOT NULL
ORDER BY ir.release_month
LIMIT 24;
""",
        validation_mode="exact",
    ),

    Exercise(
        id="M4E2",
        module="IV · Macroeconomic Intelligence & Econometrics",
        module_order=4,
        title="Real Returns: Inflation-Adjusted Performance",
        tier="Analyst",
        topic="Fisher Equation · CPI Join · Real vs Nominal Return",
        finance_context=(
            "The Fisher equation (Irving Fisher, 1930) states that the real interest "
            "rate ≈ nominal rate − inflation rate: rᵣₑₐₗ ≈ rₙₒₘᵢₙₐₗ − π. All "
            "long-horizon investment decisions — pension funds, sovereign wealth funds, "
            "endowments — are made in real (inflation-adjusted) terms, because "
            "purchasing power, not nominal wealth, determines living standards. "
            "In 2022, with CPI reaching 9.1% in the US and 11.1% in the UK, a "
            "portfolio with +5% nominal return delivered −4% to −6% in real terms. "
            "This collapse in real returns was the defining financial story of 2022, "
            "erasing decades of savings for millions of investors who focused only "
            "on nominal figures."
        ),
        career_relevance=(
            "ROLES:  Investment Strategist · Pension Fund Manager · Liability-Driven "
            "Investment (LDI) Analyst · Central Bank Economist · Actuary\n\n"
            "FIRMS:  Pension funds (USS, ATP Denmark, CalPERS) · Sovereign wealth funds "
            "(Norwegian GPFG $1.7tn, GIC Singapore) · Insurance (Aviva, Legal & General) "
            "· Central banks (BoE, ECB Monetary Policy function)\n\n"
            "WHY IT MATTERS:  Pension funds are legally required to report returns in "
            "real terms to beneficiaries (under the Pensions Act 2004 in the UK, "
            "ERISA in the US). LDI strategies — which invest to match inflation-linked "
            "liabilities — collapsed spectacularly in September 2022, requiring BoE "
            "emergency gilt purchases. Understanding real returns prevented this crisis "
            "from being worse. Pension investment analysts earn £60–100k; CIO roles "
            "at large pension funds earn £250–500k.\n\n"
            "CERTIFICATIONS:  CFA Level 2 (fixed income, inflation-linked bonds) · "
            "FIA/FFA (Fellow of the Institute and Faculty of Actuaries) · "
            "IMC (Investment Management Certificate, CFA Society UK)"
        ),
        description=(
            "Compute annual nominal and inflation-adjusted (real) returns\n"
            "for all 5 tickers, using CPI_YoY from macro_indicators.\n\n"
            "  nominal_return = (end_price / start_price) − 1\n"
            "  real_return    ≈ nominal_return_pct − avg_CPI_YoY\n\n"
            "CTE annual_prices: MIN_BY / MAX_BY to get start and end-of-year prices.\n"
            "CTE annual_cpi: AVG(CPI_YoY) per year from macro_indicators.\n\n"
            "Return: ticker, year, nominal_return_pct, cpi_yoy_pct,\n"
            "        real_return_pct, real_return_sign\n"
            "Order by year ASC, real_return_pct DESC"
        ),
        schema_hint=(
            "equity_prices(ticker, trade_date, close_price)\n"
            "macro_indicators(release_date, indicator_name, value)"
        ),
        learning_objective="Compute real (inflation-adjusted) returns by aggregating both equity and CPI data to the same time horizon — applying the Fisher equation in SQL.",
        common_mistake="Subtracting daily CPI from daily returns. CPI_YoY is an annual figure (e.g. 7.5%) while a daily log-return is ~0.03%. You must first aggregate equity returns to annual before comparing with annual CPI. Mismatched time horizons produce nonsensical real return figures.",
        key_takeaway="Fisher equation: real_return ≈ nominal_return − inflation. Always match the time horizon of both variables before subtracting. In 2022 with 9% US CPI, a portfolio with 5% nominal return delivered −4% real return — eroding purchasing power despite apparent gains.",
        hint_1="CTE annual_prices: GROUP BY ticker, EXTRACT(YEAR FROM trade_date). Use MIN_BY(close_price, trade_date) for start price, MAX_BY for end price.",
        hint_2="CTE annual_cpi: WHERE indicator_name='CPI_YoY' GROUP BY EXTRACT(YEAR FROM release_date). real_return_pct = (nominal_return * 100) - avg_cpi_yoy.",
        solution_query="""
WITH annual_prices AS (
    SELECT
        ticker,
        EXTRACT(YEAR FROM trade_date)::INTEGER  AS year,
        MIN_BY(close_price, trade_date)         AS start_price,
        MAX_BY(close_price, trade_date)         AS end_price
    FROM equity_prices
    GROUP BY ticker, EXTRACT(YEAR FROM trade_date)
),
annual_returns AS (
    SELECT
        ticker,
        year,
        ROUND(end_price / start_price - 1, 4)  AS nominal_return
    FROM annual_prices
),
annual_cpi AS (
    SELECT
        EXTRACT(YEAR FROM release_date)::INTEGER  AS year,
        ROUND(AVG(value), 2)                      AS avg_cpi_yoy
    FROM macro_indicators
    WHERE indicator_name = 'CPI_YoY'
    GROUP BY EXTRACT(YEAR FROM release_date)
)
SELECT
    ar.ticker,
    ar.year,
    ROUND(ar.nominal_return * 100, 2)                          AS nominal_return_pct,
    ac.avg_cpi_yoy                                             AS cpi_yoy_pct,
    ROUND((ar.nominal_return * 100) - ac.avg_cpi_yoy, 2)      AS real_return_pct,
    CASE
        WHEN (ar.nominal_return * 100) - ac.avg_cpi_yoy > 0
        THEN 'POSITIVE' ELSE 'NEGATIVE'
    END                                                        AS real_return_sign
FROM annual_returns ar
JOIN annual_cpi ac ON ac.year = ar.year
ORDER BY ar.year, real_return_pct DESC;
""",
        validation_mode="exact",
    ),

    Exercise(
        id="M4E3",
        module="IV · Macroeconomic Intelligence & Econometrics",
        module_order=4,
        title="CAPM Beta: Rolling Market Sensitivity",
        tier="Quant",
        topic="CAPM · Covariance · Beta = CORR × σᵢ/σₘ · Window Functions",
        finance_context=(
            "The Capital Asset Pricing Model (Sharpe, 1964; Lintner, 1965; Mossin, 1966) "
            "defines beta as the sensitivity of an asset's return to the market: "
            "β = Cov(rᵢ, rₘ) / Var(rₘ) = ρ(rᵢ,rₘ) × σᵢ/σₘ. β > 1 means the asset "
            "amplifies market moves (aggressive); β < 1 means it dampens them "
            "(defensive). Beta appears in three critical applications: (1) CAPM "
            "required return = rf + β(rₘ − rf), used in DCF models for cost of equity; "
            "(2) portfolio beta = Σwᵢβᵢ, for hedging and market exposure management; "
            "(3) factor decomposition in risk models (Barra, Axioma). Rolling 63-day "
            "beta captures regime changes — beta typically rises during stress periods "
            "as correlations converge (a phenomenon called 'correlation breakdown')."
        ),
        career_relevance=(
            "ROLES:  Equity Research Analyst · Corporate Finance Analyst · "
            "Risk Model Quant · Factor Investor (Smart Beta PM)\n\n"
            "FIRMS:  Bulge brackets (equity research: Goldman Sachs, Morgan Stanley) · "
            "Big Four (transaction advisory DCF models: Deloitte, KPMG) · "
            "Factor/smart beta asset managers (MSCI, FTSE Russell, Dimensional) · "
            "Private equity (LBO model cost of equity)\n\n"
            "WHY IT MATTERS:  Beta is the most tested concept in CFA (all 3 levels) "
            "and is central to every DCF model in corporate finance. Investment banking "
            "analysts use beta daily to estimate WACC (Weighted Average Cost of Capital) "
            "in M&A transactions worth billions. IB analyst roles: £70–90k base + "
            "£50–100k bonus. Corporate finance at PE firms: £80–120k.\n\n"
            "CERTIFICATIONS:  CFA (all 3 levels — beta is omnipresent) · "
            "ACCA (corporate finance paper) · IMC"
        ),
        description=(
            "Compute the rolling 63-day CAPM beta for AAPL, MSFT, JPM, and GS\n"
            "against the SPY benchmark (the S&P 500 proxy).\n\n"
            "  β(t) = CORR(rᵢ, rₘ) × STDDEV(rᵢ) / STDDEV(rₘ)\n\n"
            "  where all three window functions use ROWS BETWEEN 62 PRECEDING\n"
            "  AND CURRENT ROW, all partitioned by ticker.\n\n"
            "Use a self-join to align each stock's returns with SPY returns\n"
            "on the same trade_date.\n\n"
            "Return: ticker, trade_date, rolling_beta_63d\n"
            "Filter: year 2022 · row count ≥ 63 · Order by ticker, trade_date · Limit 40"
        ),
        schema_hint="equity_prices(ticker, trade_date, close_price) — SPY is the market proxy.",
        learning_objective="Compute rolling CAPM beta using the mathematical identity β = CORR(rᵢ,rₘ) × σᵢ/σₘ, expressed with three window functions sharing a single WINDOW clause alias.",
        common_mistake="Not using a WINDOW clause alias — writing the ROWS BETWEEN frame three separate times in CORR, STDDEV numerator, and STDDEV denominator. Even a one-character difference between the three frames produces mathematically inconsistent beta estimates.",
        key_takeaway="Define the rolling window ONCE with WINDOW w AS (...) and reference w three times. β = CORR(rᵢ, rₘ) × STDDEV_POP(rᵢ) / STDDEV_POP(rₘ). Beta > 1 = amplifies market moves (growth); Beta < 1 = dampens them (defensive/low-vol).",
        hint_1="CTE log_returns: compute LN(close/LAG(close)) for all tickers. Self-join: FROM log_returns stock JOIN log_returns mkt ON trade_date AND mkt.ticker='SPY' WHERE stock.ticker != 'SPY'.",
        hint_2="Beta = CORR(stock_return, mkt_return) OVER (...) * STDDEV_POP(stock_return) OVER (...) / NULLIF(STDDEV_POP(mkt_return) OVER (...), 0). Use ROWS BETWEEN 62 PRECEDING.",
        solution_query="""
WITH log_returns AS (
    SELECT
        ticker,
        trade_date,
        LN(close_price / LAG(close_price) OVER (
            PARTITION BY ticker ORDER BY trade_date
        )) AS log_return
    FROM equity_prices
),
paired AS (
    SELECT
        s.ticker,
        s.trade_date,
        s.log_return  AS stock_return,
        m.log_return  AS market_return,
        ROW_NUMBER() OVER (PARTITION BY s.ticker ORDER BY s.trade_date) AS rn
    FROM log_returns s
    JOIN log_returns m
      ON  s.trade_date = m.trade_date
      AND m.ticker     = 'SPY'
    WHERE s.ticker      != 'SPY'
      AND s.log_return  IS NOT NULL
      AND m.log_return  IS NOT NULL
)
SELECT
    ticker,
    trade_date,
    ROUND(
        CORR(stock_return, market_return) OVER w
        * STDDEV_POP(stock_return)        OVER w
        / NULLIF(STDDEV_POP(market_return) OVER w, 0),
    4) AS rolling_beta_63d
FROM paired
WHERE EXTRACT(YEAR FROM trade_date) = 2022
  AND rn >= 63
WINDOW w AS (
    PARTITION BY ticker
    ORDER BY trade_date
    ROWS BETWEEN 62 PRECEDING AND CURRENT ROW
)
ORDER BY ticker, trade_date
LIMIT 40;
""",
        validation_mode="exact",
    ),

    Exercise(
        id="M4E4",
        module="IV · Macroeconomic Intelligence & Econometrics",
        module_order=4,
        title="Economic Regime Classification",
        tier="Associate",
        topic="CASE WHEN · Regime Labelling · Conditional Aggregation",
        finance_context=(
            "The ISM Manufacturing Purchasing Managers Index (PMI) is the leading "
            "indicator most closely watched by equity strategists. The threshold "
            "rule — ISM > 50 signals expansion, ISM < 50 contraction — is grounded "
            "in economics: the ISM surveys purchasing managers on whether orders, "
            "production, and employment are higher/lower than the prior month. "
            "Regime-dependent asset allocation is the foundation of Tactical Asset "
            "Allocation (TAA): multi-asset managers increase equity weight in "
            "expansion regimes and rotate to bonds in contraction. BlackRock, "
            "JP Morgan AM, and Goldman Sachs AM publish annual 'economic cycle' "
            "frameworks that are direct applications of this regime classification."
        ),
        career_relevance=(
            "ROLES:  Asset Allocator · Macro / Multi-Asset Portfolio Manager · "
            "Economic Research Analyst · CIO Office Analyst · Central Bank Researcher\n\n"
            "FIRMS:  Multi-asset managers (BlackRock, PIMCO, Schroders, Aviva Investors) "
            "· Pension fund CIO offices · Macro hedge funds · Central banks (monetary "
            "policy and research departments)\n\n"
            "WHY IT MATTERS:  Regime-conditional return statistics form the backbone "
            "of 'economic cycle' investment frameworks used by every major asset "
            "manager. BlackRock Investment Institute, Goldman Sachs Investment Strategy "
            "Group, and JP Morgan's Long-Term Capital Market Assumptions are all built "
            "on this type of regime analysis. Multi-asset PMs earn £120–300k at "
            "major asset managers; CIO roles at pension funds: £300–600k.\n\n"
            "CERTIFICATIONS:  CFA Level 3 (asset allocation, portfolio management) · "
            "CAIA Level 2 (alternative risk premia) · CIPM"
        ),
        description=(
            "Classify each ISM release as EXPANSION / CONTRACTION / NEUTRAL\n"
            "and compute SPY's average monthly return conditional on each regime.\n\n"
            "  EXPANSION:   ISM ≥ 52\n"
            "  CONTRACTION: ISM ≤ 48\n"
            "  NEUTRAL:     48 < ISM < 52\n\n"
            "This answers: 'Does the stock market perform better when manufacturing\n"
            "is expanding?' — a core question in macro-driven asset allocation.\n\n"
            "Return: regime, months_count, avg_spy_return_pct,\n"
            "        vol_pct, worst_month_pct, best_month_pct\n"
            "Order by avg_spy_return_pct DESC"
        ),
        schema_hint=(
            "macro_indicators(release_date, indicator_name, value)\n"
            "equity_prices(ticker, trade_date, close_price)"
        ),
        learning_objective="Classify economic time periods into discrete regimes with CASE WHEN and compute regime-conditional return statistics — the foundation of tactical asset allocation strategies.",
        common_mistake="Using ISM > 50 as the single expansion threshold instead of the dual threshold (≥52 / ≤48) with a neutral zone. The 50 boundary is very noisy — ISM oscillates around 50 frequently. The 52/48 thresholds with a neutral zone reduce false regime switches by ~60%.",
        key_takeaway="Regime-conditional statistics (average return per regime) answer the key TAA question: 'When should I be overweight equities?' The ISM ≥52 / ≤48 threshold rule directly maps to the economic cycle overlays published by BlackRock, JPMorgan AM, and Schroders.",
        hint_1="Reuse the spy_monthly and spy_returns CTEs from M4E1. Join ism regime labels to spy_returns using the NEXT month convention: sr.month_start = CAST(release_month + INTERVAL '1 month' AS DATE).",
        hint_2="Final SELECT: GROUP BY regime, aggregate AVG/STDDEV_POP/MIN/MAX of monthly_return. ROUND(...*100, 2) to express as percentage.",
        solution_query="""
WITH spy_monthly AS (
    SELECT
        CAST(DATE_TRUNC('month', trade_date) AS DATE)  AS month_start,
        MAX_BY(close_price, trade_date)                AS eom_close
    FROM equity_prices
    WHERE ticker = 'SPY'
    GROUP BY CAST(DATE_TRUNC('month', trade_date) AS DATE)
),
spy_returns AS (
    SELECT
        month_start,
        ROUND(eom_close / LAG(eom_close) OVER (ORDER BY month_start) - 1, 4)
            AS monthly_return
    FROM spy_monthly
),
ism_regimes AS (
    SELECT
        CAST(DATE_TRUNC('month', release_date) AS DATE) AS release_month,
        CASE
            WHEN value >= 52 THEN 'EXPANSION'
            WHEN value <= 48 THEN 'CONTRACTION'
            ELSE 'NEUTRAL'
        END AS regime
    FROM macro_indicators
    WHERE indicator_name = 'ISM_Manufacturing'
),
regime_returns AS (
    SELECT
        ir.regime,
        sr.monthly_return
    FROM ism_regimes ir
    JOIN spy_returns sr
      ON sr.month_start = CAST(ir.release_month + INTERVAL '1 month' AS DATE)
    WHERE sr.monthly_return IS NOT NULL
)
SELECT
    regime,
    COUNT(*)                                       AS months_count,
    ROUND(AVG(monthly_return)        * 100, 2)    AS avg_spy_return_pct,
    ROUND(STDDEV_POP(monthly_return) * 100, 2)    AS vol_pct,
    ROUND(MIN(monthly_return)        * 100, 2)    AS worst_month_pct,
    ROUND(MAX(monthly_return)        * 100, 2)    AS best_month_pct
FROM regime_returns
GROUP BY regime
ORDER BY avg_spy_return_pct DESC;
""",
        validation_mode="columns",
    ),

    Exercise(
        id="M4E5",
        module="IV · Macroeconomic Intelligence & Econometrics",
        module_order=4,
        title="Rolling Sharpe Ratio",
        tier="Quant",
        topic="Sharpe Ratio · Risk-Adjusted Return · Rolling Window",
        finance_context=(
            "The Sharpe Ratio (William Sharpe, 1966, Nobel Prize 1990) is the "
            "canonical measure of risk-adjusted return: SR = (E[rₚ] − rf) / σₚ. "
            "It answers: 'How much excess return am I earning per unit of risk?' "
            "A Sharpe > 1.0 is considered attractive; > 2.0 is exceptional. "
            "The rolling 63-day Sharpe reveals strategy consistency across market "
            "regimes — a fund whose Sharpe collapses to −0.5 in 2022's rate-shock "
            "environment signals factor crowding or macro sensitivity that a static "
            "full-period Sharpe would obscure. AIMA (Alternative Investment Management "
            "Association) requires hedge funds to report rolling Sharpe in standardised "
            "DDQs (Due Diligence Questionnaires) provided to institutional allocators."
        ),
        career_relevance=(
            "ROLES:  Hedge Fund PM · Fund of Funds (FoF) Analyst · Institutional "
            "Allocator · Investment Consultant · Prime Brokerage Risk Analyst\n\n"
            "FIRMS:  Hedge fund allocators (endowments: Yale, Harvard, Oxford) · "
            "Fund of funds (Man FRM, Blackstone Alternative Asset Management) · "
            "Institutional consultants (Mercer, Willis Towers Watson, Aon) · "
            "Prime brokers (Goldman Sachs PB, Morgan Stanley)\n\n"
            "WHY IT MATTERS:  No institutional allocator will commit capital without "
            "reviewing rolling Sharpe Ratios across market regimes. The Sharpe Ratio "
            "is also the primary objective function in portfolio optimisation (max SR "
            "= find the tangency portfolio on the Efficient Frontier). FoF analysts "
            "who can decompose and audit Sharpe using SQL earn £80–150k; senior "
            "allocators at large endowments earn £200–400k.\n\n"
            "CERTIFICATIONS:  CFA Level 3 (performance evaluation) · "
            "CAIA (alternative investments due diligence) · "
            "FRM Part 2 (investment risk)"
        ),
        description=(
            "Compute the 63-day rolling Sharpe Ratio for all 5 tickers.\n\n"
            "  SR = (AVG(rₜ) − rf_daily) × 252\n"
            "       ─────────────────────────────\n"
            "       STDDEV_POP(rₜ) × √252\n\n"
            "  where rf_daily = 0.05 / 252 (5% annual risk-free rate)\n\n"
            "Use a WINDOW clause to avoid repeating the frame definition.\n\n"
            "Return: ticker, trade_date, rolling_sharpe_63d\n"
            "Filter: year 2022 · row_num ≥ 63 · Order by ticker, trade_date · Limit 40"
        ),
        schema_hint="equity_prices(ticker, trade_date, close_price)",
        learning_objective="Compute the rolling Sharpe Ratio with a named WINDOW clause that is shared across the numerator and denominator — avoiding the most common implementation error in rolling performance metrics.",
        common_mistake="Placing the rolling window function inside a WHERE clause. DuckDB and PostgreSQL both forbid window functions in WHERE. The correct pattern is: compute in a CTE, then filter in the outer SELECT. Also: computing (AVG(r) / STDDEV(r)) × √252 instead of ((AVG(r) − rf) / STDDEV(r)) × √252 — omitting the risk-free rate gives the 'Information Ratio vs zero', not the Sharpe Ratio.",
        key_takeaway="The WINDOW w AS (...) clause is a reusable frame definition. Reference it in AVG(...) OVER w and STDDEV_POP(...) OVER w to guarantee both use the exact same window. Always subtract the daily risk-free rate (rf/252) before dividing by volatility.",
        hint_1="CTE log_returns: LN(close/LAG(close)) per ticker. Then: (AVG(log_return) OVER w - 0.05/252) * 252 / NULLIF(STDDEV_POP(log_return) OVER w * SQRT(252), 0)",
        hint_2="WINDOW w AS (PARTITION BY ticker ORDER BY trade_date ROWS BETWEEN 62 PRECEDING AND CURRENT ROW) — define once, reuse in numerator and denominator.",
        solution_query="""
WITH log_returns AS (
    -- Step 1: raw log-returns (first row per ticker is NULL — drop in next CTE)
    SELECT
        ticker,
        trade_date,
        LN(close_price / LAG(close_price) OVER (
            PARTITION BY ticker ORDER BY trade_date
        )) AS log_return
    FROM equity_prices
),
filtered AS (
    -- Step 2: remove NULL first rows; assign clean row numbers for warm-up filter
    SELECT
        ticker,
        trade_date,
        log_return,
        ROW_NUMBER() OVER (
            PARTITION BY ticker ORDER BY trade_date
        ) AS rn
    FROM log_returns
    WHERE log_return IS NOT NULL
),
sharpe_calc AS (
    -- Step 3: rolling 63-day Sharpe = (mean_excess_return * 252) / (vol * sqrt252)
    SELECT
        ticker,
        trade_date,
        rn,
        ROUND(
            ((AVG(log_return) OVER w) - 0.05 / 252) * 252
            / NULLIF(STDDEV_POP(log_return) OVER w * SQRT(252), 0),
        3) AS rolling_sharpe_63d
    FROM filtered
    WINDOW w AS (
        PARTITION BY ticker
        ORDER BY trade_date
        ROWS BETWEEN 62 PRECEDING AND CURRENT ROW
    )
)
SELECT
    ticker,
    trade_date,
    rolling_sharpe_63d
FROM sharpe_calc
WHERE EXTRACT(YEAR FROM trade_date) = 2022
  AND rn >= 63
ORDER BY ticker, trade_date
LIMIT 40;
""",
        validation_mode="exact",
    ),

    Exercise(
        id="M4E6",
        module="IV · Macroeconomic Intelligence & Econometrics",
        module_order=4,
        title="Monetary Policy Rate Sensitivity",
        tier="Quant",
        topic="Fed Funds Rate · Duration Risk · CORR() Monthly · Policy Transmission",
        finance_context=(
            "Interest rate sensitivity — or 'equity duration' — measures how much an "
            "asset's price changes in response to a shift in the risk-free rate. "
            "Discounted Cash Flow theory (Gordon Growth Model: P = D / (r − g)) "
            "predicts that higher discount rates compress asset prices. Long-duration "
            "assets (high-P/E growth stocks like AAPL and MSFT, whose cash flows are "
            "weighted far into the future) are more rate-sensitive than short-duration "
            "value stocks (like JPM, where near-term earnings dominate). The 2022 "
            "Fed hiking cycle provided a dramatic live test: growth stocks fell 30–50%, "
            "while banks (which benefit from rising net interest margins) held up or "
            "rose. This 'equity duration' framework is used by Goldman Sachs Equity "
            "Strategy and by rates desks to cross-hedge equity risk with bond futures."
        ),
        career_relevance=(
            "ROLES:  Rates Strategist · Fixed Income Quant · Cross-Asset Macro "
            "Analyst · Equity Duration Researcher · Monetary Policy Analyst\n\n"
            "FIRMS:  Investment bank rates desks (HSBC, Barclays, Société Générale) · "
            "Fixed income asset managers (PIMCO $1.8tn, LGIM, Insight Investment) · "
            "Macro hedge funds (Brevan Howard, BlueCrest) · Central banks\n\n"
            "WHY IT MATTERS:  The 2022 rate shock was the largest bond market drawdown "
            "in 100 years and caused an £800bn LDI crisis in UK pension funds. "
            "Understanding equity-rate correlation is now a mandatory topic in ICAAP "
            "submissions, IRRBB (Interest Rate Risk in the Banking Book) frameworks, "
            "and Pillar 2 capital requirements. Rates strategists at top banks earn "
            "£150–350k; senior macro analysts at hedge funds £400k–£1M+.\n\n"
            "CERTIFICATIONS:  CFA Level 2 (fixed income, monetary policy) · "
            "FRM Part 2 (interest rate risk) · CQF (rates modelling module)"
        ),
        description=(
            "Measure which equities are most sensitive to Fed Funds rate hikes\n"
            "by computing the Pearson correlation between:\n"
            "  • Monthly Fed Funds rate change (basis points)\n"
            "  • Equity monthly return in the FOLLOWING month\n\n"
            "A negative correlation means the stock falls when rates rise —\n"
            "evidence of long equity duration (growth stock behaviour).\n\n"
            "Return: ticker, rate_sensitivity (= correlation), avg_rate_change_bp,\n"
            "        observations\n"
            "Order by rate_sensitivity ASC (most rate-sensitive first)"
        ),
        schema_hint=(
            "macro_indicators(release_date, indicator_name, value)\n"
            "equity_prices(ticker, trade_date, close_price)"
        ),
        learning_objective="Measure cross-asset sensitivity to monetary policy by correlating monthly rate changes with lagged equity returns — quantifying equity duration in SQL.",
        common_mistake="Joining the Fed Funds rate change to the same month as the equity return. Rate announcements instantly reprice assets. The equity return impact manifests in the FOLLOWING month as the real economy absorbs the policy transmission. Contemporaneous joins overestimate short-term sensitivity.",
        key_takeaway="Negative rate_sensitivity (correlation close to −1) = long-duration equity: the stock acts like a long-dated bond, falling when rates rise. Positive sensitivity (banks like JPM) reflects net interest margin expansion. This equity duration analysis is the foundation of cross-asset hedging strategies.",
        hint_1="CTE fed_changes: LAG(value) OVER (ORDER BY release_date) for prior rate. rate_change_bp = value - prior. CTE stock_monthly: MAX_BY(close_price, trade_date) per ticker per month.",
        hint_2="JOIN fed_changes to stock_returns ON sr.month_start = CAST(release_month + INTERVAL '1 month' AS DATE). CORR(rate_change_bp, monthly_return) aggregated by ticker.",
        solution_query="""
WITH fed_changes AS (
    SELECT
        CAST(DATE_TRUNC('month', release_date) AS DATE)  AS release_month,
        value - LAG(value) OVER (ORDER BY release_date)  AS rate_change_bp
    FROM macro_indicators
    WHERE indicator_name = 'FedFunds_Rate'
),
stock_monthly AS (
    SELECT
        ticker,
        CAST(DATE_TRUNC('month', trade_date) AS DATE)  AS month_start,
        MAX_BY(close_price, trade_date)                AS eom_close
    FROM equity_prices
    GROUP BY ticker, CAST(DATE_TRUNC('month', trade_date) AS DATE)
),
stock_returns AS (
    SELECT
        ticker,
        month_start,
        ROUND(eom_close / LAG(eom_close) OVER (
            PARTITION BY ticker ORDER BY month_start
        ) - 1, 4) AS monthly_return
    FROM stock_monthly
)
SELECT
    sr.ticker,
    ROUND(CORR(fc.rate_change_bp, sr.monthly_return), 4)  AS rate_sensitivity,
    ROUND(AVG(fc.rate_change_bp), 2)                       AS avg_rate_change_bp,
    COUNT(*)                                               AS observations
FROM fed_changes fc
JOIN stock_returns sr
  ON sr.month_start = CAST(fc.release_month + INTERVAL '1 month' AS DATE)
WHERE fc.rate_change_bp IS NOT NULL
  AND sr.monthly_return IS NOT NULL
GROUP BY sr.ticker
ORDER BY rate_sensitivity ASC;
""",
        validation_mode="exact",
    ),
]


# ── Lookup helpers ─────────────────────────────────────────────────────────────

EXERCISE_INDEX: dict[str, Exercise] = {ex.id: ex for ex in EXERCISES}


def get_exercises_by_module(module: str) -> list[Exercise]:
    """Return all exercises belonging to a given module name."""
    return [ex for ex in EXERCISES if ex.module == module]


def get_ordered_modules() -> list[str]:
    """Return module names in display order (by module_order, deduplicated)."""
    seen: set[str] = set()
    result: list[str] = []
    for ex in sorted(EXERCISES, key=lambda e: (e.module_order, e.id)):
        if ex.module not in seen:
            seen.add(ex.module)
            result.append(ex.module)
    return result
