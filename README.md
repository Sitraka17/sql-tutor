# SQL Tutor — MSc Quantitative Finance

**Durham Business School · By Sitraka Forler**

An interactive SQL learning application designed for Master's students in Quantitative Finance. Students write real financial SQL queries against in-memory DuckDB databases seeded with realistic OHLCV market data, trade ledgers, and macroeconomic indicators.

## 🎯 Choose Your Interface

### 🖥️ **Web Version** (Modern UI — Recommended)
- Modern, responsive browser-based interface
- Beautiful dashboard with module navigator
- Real-time SQL editor with syntax highlighting
- Interactive database schema explorer
- Progress tracking and scoring

**Start web version:**
```bash
chmod +x start-web.sh
./start-web.sh
# Open http://localhost:3000
```

📖 **[View Web Version Guide →](WEB_README.md)**

### 🖲️ **Terminal Version** (TUI)
- Lightweight, terminal-only interface
- Works over SSH
- No browser required

**Start terminal version:**
```bash
pip install -e .
python -m sql_tutor
```

---

## Why SQL for Quantitative Finance?

Every financial institution — investment banks, hedge funds, asset managers, central banks — stores its market data, risk metrics, and trade history in relational databases. SQL is the universal query language that connects a finance professional to this data. The difference between a graduate who can query a database and one who cannot is often the difference between producing insight in minutes versus days.

This app teaches SQL through the lens of real financial problems: computing realised volatility, detecting settlement failures, building mean-reversion signals, estimating CAPM beta, and measuring monetary policy sensitivity.

---

## Curriculum

### Module I — Market Data & Trade Ledgers (4 exercises)
| ID | Level | Exercise |
|----|-------|----------|
| M1E1 | 🔵 Analyst | End-of-Day Price Snapshot |
| M1E2 | 🔵 Analyst | Gross Notional Exposure by Desk |
| M1E3 | 🟠 Associate | T+2 Settlement Failure Detection |
| M1E4 | 🔴 Quant | Point-in-Time Macro Data Join |

### Module II — Risk Metrics & Market Microstructure (4 exercises)
| ID | Level | Exercise |
|----|-------|----------|
| M2E1 | 🔵 Analyst | Trend Filter: 20-Day SMA |
| M2E2 | 🟠 Associate | Annualised Realised Volatility |
| M2E3 | 🟠 Associate | Maximum Drawdown — 2022 Rate Shock |
| M2E4 | 🟠 Associate | Trader Performance Attribution |

### Module III — Alpha Research & Signal Generation (4 exercises)
| ID | Level | Exercise |
|----|-------|----------|
| M3E1 | 🔴 Quant | RSI-14 Momentum Oscillator |
| M3E2 | 🔴 Quant | Mean-Reversion Entry Signal |
| M3E3 | 🔴 Quant | Portfolio NAV Compounding |
| M3E4 | 🔴 Quant | Cross-Asset Return Correlation |

### Module IV — Macroeconomic Intelligence & Econometrics (6 exercises)
| ID | Level | Exercise |
|----|-------|----------|
| M4E1 | 🟠 Associate | ISM Surprise & Equity Market Reaction |
| M4E2 | 🔵 Analyst | Real Returns: Inflation-Adjusted Performance |
| M4E3 | 🔴 Quant | CAPM Beta: Rolling Market Sensitivity |
| M4E4 | 🟠 Associate | Economic Regime Classification |
| M4E5 | 🔴 Quant | Rolling Sharpe Ratio |
| M4E6 | 🔴 Quant | Monetary Policy Rate Sensitivity |

---

## Features

- **In-process DuckDB engine** — no server setup required; runs entirely in memory
- **Realistic financial datasets** — OHLCV prices (5 tickers, 2020–2023), OMS trade ledger (5,000 trades), monthly macro indicators (ISM, CPI, NFP, Fed Funds)
- **Three-tab exercise panel**: 📈 Economic Theory · 💼 Career Relevance · 📋 Task
- **Auto-grader** — exact result comparison with tolerance for floating-point rounding
- **Progressive hints** — two levels of hints with score penalties (−4 pts, −7 pts)
- **Per-student progress tracking** — persisted in `~/.sql_tutor_progress.db`
- **Career context per exercise** — job titles, firms, salary ranges, certifications for every concept

## Difficulty Tiers

| Tier | Meaning | Typical roles |
|------|---------|---------------|
| 🔵 Analyst | Foundations — Day 1 at any bank or fund | Graduate analyst, fund accountant |
| 🟠 Associate | Intermediate — VP-level technical competency | Risk analyst, operations manager |
| 🔴 Quant | Advanced — Quantitative research level | Quant researcher, systematic trader |

---

## Installation

```bash
# Clone the repository
git clone https://github.com/Sitraka17/sql-tutor.git
cd sql-tutor

# Create virtual environment and install dependencies (requires Python 3.11+)
pip install uv
uv venv
source .venv/bin/activate
uv pip install -e .

# Launch
sql-tutor --student "Your Name"
```

### Requirements
- Python 3.11+
- macOS, Linux, or Windows Terminal

### Dependencies
- [Textual](https://github.com/Textualize/textual) ≥ 0.61 — TUI framework
- [DuckDB](https://duckdb.org/) ≥ 0.10 — in-process analytical SQL engine
- [Rich](https://github.com/Textualize/rich) ≥ 13.7 — terminal formatting
- [Pandas](https://pandas.pydata.org/) ≥ 2.2 — result validation
- [Typer](https://typer.tiangolo.com/) ≥ 0.12 — CLI interface

---

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `F5` | Execute SQL query |
| `F1` | Show hint (costs points if correct) |
| `F2` | Reveal reference solution |
| `Ctrl+N` | Next exercise |
| `Ctrl+P` | Previous exercise |
| `Ctrl+Q` | Quit |

---

## Scoring

| Condition | Points |
|-----------|--------|
| Correct, no hints | 10 pts |
| Correct after Hint 1 | 6 pts |
| Correct after Hint 2 | 3 pts |
| Maximum score | 180 pts (18 exercises × 10) |

Progress and scores persist in `~/.sql_tutor_progress.db` (SQLite). Reset with:
```bash
sql-tutor --student "Your Name" --reset
```

---

## Financial Datasets

All data is synthetically generated with a fixed random seed (reproducible):

| Table | Description | Rows |
|-------|-------------|------|
| `equity_prices` | OHLCV for AAPL, MSFT, JPM, GS, SPY (2020–2023) | ~5,000 |
| `trade_ledger` | Simulated OMS blotter across 4 desks, 15 traders | 5,000 |
| `macro_indicators` | Monthly ISM, CPI, NFP, Fed Funds Rate (with surprise_pct) | ~288 |
| `corporate_actions` | Splits, dividends, buybacks | 5 |

---

## Pedagogical Design

Each exercise includes:
- **🎯 Learning Objective** — the specific SQL skill being taught
- **📈 Economic Theory** — market context, academic references (Markowitz, Sharpe, Black-Scholes, etc.)
- **💼 Career Relevance** — named job titles, firms, salary ranges, and certifications
- **⚠ Common Mistake** — the most frequent error students make, with explanation
- **🎓 Key Takeaway** — revealed on successful completion

---

## Course Context

This app accompanies the *Python & SQL for Quantitative Finance* module at Durham Business School, designed for students targeting careers in:
- Investment banking (risk, trading, research)
- Asset management (quant research, portfolio management)
- Hedge funds (systematic strategies, stat-arb)
- Financial technology (data engineering, fintech quant)
- Central banks and regulatory bodies (BoE, ECB, FCA)

---

*Built with [Textual](https://textual.textualize.io/) + [DuckDB](https://duckdb.org/) · Durham Business School · Sitraka Forler*
