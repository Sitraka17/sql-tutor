"""
database.py
DuckDB in-process financial database with synthetic but realistic data.
Seeded once per session; re-created on each app start (stateless SQL engine).
"""
from __future__ import annotations
import logging
import duckdb
import numpy as np
import pandas as pd

log = logging.getLogger(__name__)

TICKERS = ["AAPL", "MSFT", "JPM", "GS", "SPY"]
START_DATE = "2020-01-02"
END_DATE = "2023-12-29"


def create_connection() -> duckdb.DuckDBPyConnection:
    """Create and seed an in-memory DuckDB connection."""
    conn = duckdb.connect(":memory:")
    _seed_equity_prices(conn)
    _seed_trade_ledger(conn)
    _seed_macro_indicators(conn)
    _seed_corporate_actions(conn)
    log.info("DuckDB seeded successfully.")
    return conn


def _seed_equity_prices(conn: duckdb.DuckDBPyConnection) -> None:
    conn.execute("""
        CREATE TABLE equity_prices (
            ticker      VARCHAR     NOT NULL,
            trade_date  DATE        NOT NULL,
            open_price  DOUBLE      NOT NULL,
            high_price  DOUBLE      NOT NULL,
            low_price   DOUBLE      NOT NULL,
            close_price DOUBLE      NOT NULL,
            volume      BIGINT      NOT NULL,
            PRIMARY KEY (ticker, trade_date)
        )
    """)

    rng = np.random.default_rng(42)
    dates = pd.bdate_range(START_DATE, END_DATE)
    n = len(dates)

    base_prices = {"AAPL": 130.0, "MSFT": 215.0, "JPM": 98.0, "GS": 225.0, "SPY": 320.0}
    base_vols   = {"AAPL": 0.022, "MSFT": 0.019, "JPM": 0.024, "GS": 0.026, "SPY": 0.013}
    base_volumes = {
        "AAPL": 80_000_000,
        "MSFT": 25_000_000,
        "JPM":  10_000_000,
        "GS":    2_000_000,
        "SPY":  70_000_000,
    }

    rows = []
    for ticker in TICKERS:
        mu = 0.0004
        sigma = base_vols[ticker]
        log_returns = rng.normal(mu - sigma**2 / 2, sigma, n)
        closes = base_prices[ticker] * np.exp(np.cumsum(log_returns))

        for date, close in zip(dates, closes):
            daily_range = close * rng.uniform(0.005, 0.025)
            high  = close + rng.uniform(0, daily_range)
            low   = close - rng.uniform(0, daily_range)
            open_ = close + rng.uniform(-daily_range * 0.5, daily_range * 0.5)
            vol   = int(base_volumes[ticker] * rng.lognormal(0, 0.4))
            rows.append((
                ticker,
                str(date.date()),
                round(open_,  4),
                round(high,   4),
                round(low,    4),
                round(close,  4),
                vol,
            ))

    df = pd.DataFrame(
        rows,
        columns=["ticker", "trade_date", "open_price", "high_price", "low_price", "close_price", "volume"],
    )
    conn.execute("INSERT INTO equity_prices SELECT * FROM df")
    log.info("Seeded equity_prices: %d rows.", len(rows))


def _seed_trade_ledger(conn: duckdb.DuckDBPyConnection) -> None:
    conn.execute("""
        CREATE TABLE trade_ledger (
            trade_id    INTEGER     PRIMARY KEY,
            ticker      VARCHAR     NOT NULL,
            trade_date  DATE        NOT NULL,
            side        VARCHAR     NOT NULL CHECK (side IN ('BUY', 'SELL')),
            quantity    INTEGER     NOT NULL,
            price       DOUBLE      NOT NULL,
            desk        VARCHAR     NOT NULL,
            trader_id   VARCHAR     NOT NULL,
            settled     BOOLEAN     NOT NULL DEFAULT FALSE
        )
    """)
    rng = np.random.default_rng(7)
    dates = pd.bdate_range(START_DATE, END_DATE)
    desks = ["Equities-EU", "Equities-US", "Macro", "Quant"]
    traders = [f"T{str(i).zfill(3)}" for i in range(1, 16)]

    rows = []
    for trade_id in range(1, 5001):
        ticker = rng.choice(TICKERS)
        date   = str(pd.Timestamp(rng.choice(dates)).date())
        side   = rng.choice(["BUY", "SELL"])
        qty    = int(rng.integers(100, 10001, 1)[0])
        base   = {"AAPL": 155, "MSFT": 280, "JPM": 130, "GS": 350, "SPY": 400}[ticker]
        price  = round(base * rng.lognormal(0, 0.05), 2)
        desk   = rng.choice(desks)
        trader = rng.choice(traders)
        settled = bool(rng.random() > 0.05)
        rows.append((trade_id, ticker, date, side, qty, price, desk, trader, settled))

    df = pd.DataFrame(
        rows,
        columns=["trade_id", "ticker", "trade_date", "side", "quantity", "price", "desk", "trader_id", "settled"],
    )
    conn.execute("INSERT INTO trade_ledger SELECT * FROM df")
    log.info("Seeded trade_ledger: %d rows.", len(rows))


def _seed_macro_indicators(conn: duckdb.DuckDBPyConnection) -> None:
    conn.execute("""
        CREATE TABLE macro_indicators (
            release_date    DATE    NOT NULL,
            indicator_name  VARCHAR NOT NULL,
            value           DOUBLE  NOT NULL,
            prior_value     DOUBLE,
            surprise_pct    DOUBLE,
            PRIMARY KEY (release_date, indicator_name)
        )
    """)
    rng = np.random.default_rng(13)
    months = pd.bdate_range(START_DATE, END_DATE, freq="BMS")
    indicators = {
        "ISM_Manufacturing": (52.0, 3.0),
        "CPI_YoY":          (2.5,  1.5),
        "NFP_000s":         (180.0, 80.0),
        "FedFunds_Rate":    (1.5,  1.0),
    }
    rows = []
    for month in months:
        for name, (base, std) in indicators.items():
            val      = round(base + rng.normal(0, std), 2)
            prior    = round(base + rng.normal(0, std), 2)
            surprise = round((val - prior) / abs(prior) * 100, 2) if prior != 0 else None
            rows.append((str(month.date()), name, val, prior, surprise))

    df = pd.DataFrame(
        rows,
        columns=["release_date", "indicator_name", "value", "prior_value", "surprise_pct"],
    )
    conn.execute("INSERT INTO macro_indicators SELECT * FROM df")
    log.info("Seeded macro_indicators: %d rows.", len(rows))


def _seed_corporate_actions(conn: duckdb.DuckDBPyConnection) -> None:
    conn.execute("""
        CREATE TABLE corporate_actions (
            ticker            VARCHAR NOT NULL,
            action_date       DATE    NOT NULL,
            action_type       VARCHAR NOT NULL CHECK (action_type IN ('SPLIT', 'DIVIDEND', 'BUYBACK')),
            adjustment_factor DOUBLE,
            dividend_amount   DOUBLE,
            PRIMARY KEY (ticker, action_date, action_type)
        )
    """)
    rows = [
        ("AAPL", "2020-08-28", "SPLIT",    4.0,  None),
        ("AAPL", "2021-02-05", "DIVIDEND", None, 0.205),
        ("MSFT", "2021-06-09", "DIVIDEND", None, 0.56),
        ("JPM",  "2022-03-11", "DIVIDEND", None, 1.00),
        ("GS",   "2021-12-15", "DIVIDEND", None, 2.00),
    ]
    df = pd.DataFrame(
        rows,
        columns=["ticker", "action_date", "action_type", "adjustment_factor", "dividend_amount"],
    )
    conn.execute("INSERT INTO corporate_actions SELECT * FROM df")
    log.info("Seeded corporate_actions: %d rows.", len(rows))
