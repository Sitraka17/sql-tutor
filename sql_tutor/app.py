"""
app.py
Main Textual TUI — Durham Business School · MSc Quantitative Finance
SQL Tutor by Sitraka Forler

Layout:
┌────────────────────────────────────────────────────────────────────────────┐
│  Durham Business School · SQL Tutor                     Score  0 / 180 pts │
├───────────────────────┬────────────────────────────────┬───────────────────┤
│  Module Navigator     │ [📈 Theory][💼 Careers][📋 Task]│  Schema Reference │
│                       │  tab content (scrollable)       │                   │
│  I · Market Data      ├────────────────────────────────┤  equity_prices    │
│    ✅ M1E1  Analyst   │  SQL Editor (code_editor)       │  trade_ledger     │
│    ✅ M1E2  Analyst   ├────────────────────────────────┤  macro_indicators │
│    ○  M1E3  Associate │  [▶ Execute F5][💡 F1][👁 F2]   │  ...              │
│  II · Risk Metrics    ├────────────────────────────────┴───────────────────┤
│    ...                │  Feedback · Result set (DataTable, 200 rows max)   │
└───────────────────────┴────────────────────────────────────────────────────┘
"""
from __future__ import annotations

import logging
from typing import ClassVar

import pandas as pd
from textual import on, work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, ScrollableContainer
from textual.reactive import reactive
from textual.widgets import (
    Button,
    DataTable,
    Footer,
    Header,
    Label,
    ListItem,
    ListView,
    Static,
    TabbedContent,
    TabPane,
    TextArea,
)

from sql_tutor.database import create_connection
from sql_tutor.welcome import WelcomeScreen
from sql_tutor.exercises import (
    EXERCISES,
    EXERCISE_INDEX,
    Exercise,
    get_ordered_modules,
    TIER_ICON,
    TIER_COLOUR,
)
from sql_tutor.grader import GradeResult, Grader
from sql_tutor.progress import DB_PATH as DB_PATH_CLI, ProgressTracker

log = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────────────────────
# Schema reference panel
# ─────────────────────────────────────────────────────────────────────────────

SCHEMA_REFERENCE = """\
[bold cyan]EQUITY_PRICES[/bold cyan]
[dim]Exchange OHLCV · 2020-01-02 → 2023-12-29[/dim]
  ticker       VARCHAR
  trade_date   DATE
  open_price   DOUBLE
  high_price   DOUBLE
  low_price    DOUBLE
  close_price  DOUBLE  ← NAV & MTM reference
  volume       BIGINT

[bold cyan]TRADE_LEDGER[/bold cyan]
[dim]OMS blotter · 5,000 equity trades[/dim]
  trade_id     INTEGER  PK
  ticker       VARCHAR
  trade_date   DATE
  side         BUY | SELL
  quantity     INTEGER
  price        DOUBLE
  desk         VARCHAR
    Equities-EU · Equities-US
    Macro · Quant
  trader_id    VARCHAR  T001…T015
  settled      BOOLEAN

[bold cyan]MACRO_INDICATORS[/bold cyan]
[dim]Monthly releases (publication-lagged!)[/dim]
  release_date    DATE
  indicator_name  VARCHAR
    ISM_Manufacturing  PMI: >50=expansion
    CPI_YoY            inflation YoY %
    NFP_000s           payrolls (000s)
    FedFunds_Rate      Fed target rate %
  value           DOUBLE
  prior_value     DOUBLE
  surprise_pct    DOUBLE  (actual-prior)/prior

[bold cyan]CORPORATE_ACTIONS[/bold cyan]
[dim]Adjust prices before return calc![/dim]
  ticker            VARCHAR
  action_date       DATE
  action_type       SPLIT|DIVIDEND|BUYBACK
  adjustment_factor DOUBLE
  dividend_amount   DOUBLE

[bold cyan]── Key Window Functions ────[/bold cyan]
  LAG(col) OVER (
    PARTITION BY ticker
    ORDER BY trade_date)
  AVG / STDDEV_POP / MAX
  CORR / MIN_BY / MAX_BY
  ROWS BETWEEN N PRECEDING
       AND CURRENT ROW
  ROW_NUMBER() · RANK()

[bold cyan]── Math & Date Functions ───[/bold cyan]
  LN(x)              log return
  SQRT(252)          annualise vol
  GREATEST(x, 0)     isolate gains
  NULLIF(x, 0)       safe division
  COALESCE(x, 0)     fill NULL
  DATE_TRUNC('month', d)
  EXTRACT(YEAR FROM d)
  d + INTERVAL '1 month'
  CAST(... AS DATE)

[bold cyan]── Finance Constants ────────[/bold cyan]
  252    trading days/year
  0.05/252  daily risk-free rate
  T+2    equity settlement
  √252   vol annualisation
  β = CORR × σᵢ/σₘ
  SR = (r̄ - rf) / σ × √252
  RSI = 100 - 100/(1+RS)
  NAV = NAV₀ × Π(1+rₜ)
"""

# ─────────────────────────────────────────────────────────────────────────────
# CSS
# ─────────────────────────────────────────────────────────────────────────────

CSS = """
Screen { background: $surface; }

Header {
    background: $primary-darken-3;
    color: $text;
    text-style: bold;
}

#main-layout { height: 1fr; }

/* ── Left navigator ─────────────────────────────────── */
#left-panel {
    width: 32;
    border-right: solid $primary-darken-1;
    background: $surface-darken-1;
}
#student-label {
    background: $primary-darken-3;
    color: $text;
    text-style: bold;
    padding: 0 1;
    height: 1;
}
#exercise-list { height: 1fr; }

ListView > ListItem {
    padding: 0 1;
    height: 2;
}
ListItem.module-header {
    background: $primary-darken-2;
    color: $accent;
    text-style: bold;
    height: 1;
}
ListItem.completed Label { color: $success; }

/* ── Centre panel ───────────────────────────────────── */
#center-panel {
    width: 1fr;
    border-right: solid $primary-darken-1;
}
#exercise-title {
    height: 2;
    padding: 0 1;
    background: $primary-darken-2;
    color: $text;
    text-style: bold;
    content-align: left middle;
}

/* Tabbed info panel */
#info-tabs {
    height: 13;
    border-bottom: solid $primary-darken-1;
}
#tab-theory, #tab-careers, #tab-task {
    padding: 0 1;
    overflow-y: auto;
    height: 1fr;
}

/* SQL Editor */
#sql-editor {
    height: 1fr;
    border-bottom: solid $primary-darken-1;
}
#button-bar {
    height: 3;
    background: $surface-darken-1;
    align: left middle;
    padding: 0 1;
}
Button { margin-right: 1; min-width: 18; }
Button.run-btn   { background: $success-darken-1; }
Button.hint-btn  { background: $warning-darken-1; }
Button.solve-btn { background: $error-darken-1;   }

/* ── Right schema panel ─────────────────────────────── */
#right-panel {
    width: 34;
    background: $surface-darken-1;
    overflow-y: auto;
    padding: 1;
}

/* ── Bottom results pane ────────────────────────────── */
#bottom-panel { height: 13; border-top: solid $primary-darken-1; }
#feedback-label {
    height: 4;
    padding: 0 1;
    content-align: left middle;
    overflow: hidden;
}
#result-table { height: 1fr; }

/* ── Score bar ──────────────────────────────────────── */
#score-bar {
    height: 1;
    background: $primary-darken-3;
    color: $text;
    content-align: right middle;
    padding: 0 1;
}
"""

# ─────────────────────────────────────────────────────────────────────────────
# Application
# ─────────────────────────────────────────────────────────────────────────────

class SQLTutorApp(App[None]):
    """
    Durham Business School — Interactive SQL Tutor
    MSc Quantitative Finance · Sitraka Forler
    """

    TITLE = "Durham Business School · SQL Tutor — MSc Quantitative Finance"
    CSS = CSS
    BINDINGS: ClassVar[list[Binding]] = [
        Binding("f5",     "run_query",      "Execute"),
        Binding("f1",     "show_hint",      "Hint"),
        Binding("f2",     "show_solution",  "Solution"),
        Binding("ctrl+n", "next_exercise",  "Next"),
        Binding("ctrl+p", "prev_exercise",  "Prev"),
        Binding("ctrl+q", "quit",           "Quit"),
    ]

    current_exercise: reactive[Exercise | None] = reactive(None)
    hint_level: reactive[int] = reactive(0)

    def __init__(self, student_name: str = "") -> None:
        super().__init__()
        self.student_name = student_name
        self._conn    = create_connection()
        self._grader  = Grader(self._conn)
        # Tracker initialised after we know the student name.
        # Web sessions use in-memory SQLite; CLI uses the persistent file.
        self._tracker: ProgressTracker | None = None
        self._last_result: GradeResult | None = None

    # ── Compose ──────────────────────────────────────────────────────────────

    def compose(self) -> ComposeResult:
        yield Header()

        with Horizontal(id="main-layout"):

            # Left — module navigator
            with Vertical(id="left-panel"):
                yield Label(f"  📊  {self.student_name}", id="student-label")
                yield ListView(id="exercise-list")

            # Centre — exercise info + editor
            with Vertical(id="center-panel"):
                yield Label(
                    "← Select an exercise from the navigator",
                    id="exercise-title",
                )

                # Three-tab info panel
                with TabbedContent(id="info-tabs"):
                    with TabPane("📈 Theory", id="tab-theory"):
                        yield Static(
                            "[dim]Select an exercise to see its economic theory.[/dim]",
                            id="content-theory",
                            markup=True,
                        )
                    with TabPane("💼 Careers", id="tab-careers"):
                        yield Static(
                            "[dim]Select an exercise to see career relevance.[/dim]",
                            id="content-careers",
                            markup=True,
                        )
                    with TabPane("📋 Task", id="tab-task"):
                        yield Static(
                            "[dim]Select an exercise to see the task.[/dim]",
                            id="content-task",
                            markup=True,
                        )

                yield TextArea.code_editor(
                    "-- Write your SQL here, then press F5 to execute.\nSELECT 1;",
                    language="sql",
                    id="sql-editor",
                )

                with Horizontal(id="button-bar"):
                    yield Button("▶  Execute  [F5]",  id="btn-run",   classes="run-btn")
                    yield Button("💡  Hint  [F1]",     id="btn-hint",  classes="hint-btn")
                    yield Button("👁  Solution  [F2]", id="btn-solve", classes="solve-btn")

            # Right — schema reference
            with ScrollableContainer(id="right-panel"):
                yield Static(SCHEMA_REFERENCE, markup=True)

        # Bottom — feedback + results
        with Vertical(id="bottom-panel"):
            yield Label("", id="feedback-label", markup=True)
            yield DataTable(id="result-table", zebra_stripes=True, cursor_type="row")

        yield Static("", id="score-bar", markup=True)
        yield Footer()

    def on_mount(self) -> None:
        if self.student_name:
            self._init_with_student(self.student_name, db_path=str(DB_PATH_CLI))
        else:
            self.push_screen(WelcomeScreen(), callback=self._on_welcome_done)

    def _on_welcome_done(self, name: str) -> None:
        self._init_with_student(name, db_path=":memory:")

    def _init_with_student(self, name: str, db_path: str) -> None:
        self.student_name = name
        self._tracker = ProgressTracker(name, db_path=db_path)
        self.query_one("#student-label", Label).update(f"  📊  {name}")
        self._populate_navigator()
        self._refresh_score_bar()

    # ── Module navigator ──────────────────────────────────────────────────────

    def _populate_navigator(self) -> None:
        lv: ListView = self.query_one("#exercise-list", ListView)
        lv.clear()

        current_module: str | None = None
        for ex in EXERCISES:
            if ex.module != current_module:
                current_module = ex.module
                short_label = ex.module
                header = ListItem(Label(f"[bold]{short_label}[/bold]"))
                header.add_class("module-header")
                lv.append(header)

            completed = self._tracker.is_completed(ex.id) if self._tracker else False
            status    = "✅" if completed else "○ "
            label_txt = f"  {status} {TIER_ICON[ex.tier]} {ex.id}  {ex.title}"
            item    = ListItem(Label(label_txt))
            item.id = f"item-{ex.id}"
            if completed:
                item.add_class("completed")
            lv.append(item)

    @on(ListView.Selected)
    def on_list_selected(self, event: ListView.Selected) -> None:
        item_id: str | None = event.item.id
        if item_id and item_id.startswith("item-"):
            ex_id = item_id.removeprefix("item-")
            if ex_id in EXERCISE_INDEX:
                self.current_exercise = EXERCISE_INDEX[ex_id]

    def watch_current_exercise(self, exercise: Exercise | None) -> None:
        if exercise is None:
            return
        self.hint_level = 0
        self._load_exercise(exercise)

    def _load_exercise(self, ex: Exercise) -> None:
        tier_col  = TIER_COLOUR[ex.tier]
        tier_icon = TIER_ICON[ex.tier]

        # ── Title bar ────────────────────────────────────────────────────────
        self.query_one("#exercise-title", Label).update(
            f"[bold][{tier_col}]{tier_icon} {ex.tier}[/{tier_col}][/bold]"
            f"  [{ex.id}]  {ex.title}"
            f"  [dim]— {ex.topic}[/dim]"
        )

        # ── Theory tab ───────────────────────────────────────────────────────
        self.query_one("#content-theory", Static).update(
            f"[bold]Economic Theory & Market Context[/bold]\n\n"
            f"{ex.finance_context}"
        )

        # ── Careers tab ──────────────────────────────────────────────────────
        self.query_one("#content-careers", Static).update(
            f"[bold]Career Relevance for MSc Graduates[/bold]\n\n"
            f"{ex.career_relevance}"
        )

        # ── Task tab ─────────────────────────────────────────────────────────
        schema_line = (
            f"\n\n[dim]─── Relevant tables ────────────────────────────[/dim]\n"
            f"[dim]{ex.schema_hint}[/dim]"
        )
        task_content = (
            f"[bold yellow]🎯 Learning Objective[/bold yellow]\n"
            f"{ex.learning_objective}\n\n"
            f"[bold]Task[/bold]\n"
            f"{ex.description}"
            f"{schema_line}\n\n"
            f"[bold red]⚠  Common Mistake[/bold red]\n"
            f"[dim]{ex.common_mistake}[/dim]"
        )
        self.query_one("#content-task", Static).update(task_content)

        # Switch to Task tab by default when a new exercise loads
        tabs: TabbedContent = self.query_one("#info-tabs", TabbedContent)
        tabs.active = "tab-task"

        # ── Reset editor ─────────────────────────────────────────────────────
        editor: TextArea = self.query_one("#sql-editor", TextArea)
        editor.load_text(
            f"-- {ex.title}\n"
            f"-- Module {ex.module}\n\n"
        )

        # ── Reset feedback ───────────────────────────────────────────────────
        self._set_feedback(
            "[dim]F5 — execute · F1 — hint (−4 pts) · F2 — reveal solution[/dim]"
        )

        # ── Clear result table ───────────────────────────────────────────────
        dt: DataTable = self.query_one("#result-table", DataTable)
        dt.clear(columns=True)
        self._last_result = None

    # ── Execute & grade ───────────────────────────────────────────────────────

    def action_run_query(self) -> None:
        self._run_query()

    @on(Button.Pressed, "#btn-run")
    def on_run_pressed(self) -> None:
        self._run_query()

    def _run_query(self) -> None:
        if self.current_exercise is None:
            self._set_feedback("[yellow]⚠  Select an exercise from the navigator first.[/yellow]")
            return

        editor: TextArea = self.query_one("#sql-editor", TextArea)
        sql = editor.text.strip()

        if not sql or all(ln.startswith("--") for ln in sql.splitlines() if ln.strip()):
            self._set_feedback("[yellow]⚠  Write a SQL query first, then press F5.[/yellow]")
            return

        self._set_feedback("[dim]⏳  Executing against DuckDB in-process engine…[/dim]")
        self._grade_and_display(sql)

    @work(thread=True)
    def _grade_and_display(self, student_sql: str) -> None:
        result = self._grader.grade(self.current_exercise, student_sql)
        self._last_result = result
        self.call_from_thread(self._update_ui_with_result, result)

    def _update_ui_with_result(self, result: GradeResult) -> None:
        ex = self.current_exercise

        if result.passed:
            score_delta = {0: 10, 1: 6, 2: 3}.get(self.hint_level, 3)
            if self._tracker:
                self._tracker.record(ex.id, passed=True, hint_level=self.hint_level)
            self._populate_navigator()
            self._refresh_score_bar()
            self._set_feedback(
                f"[bold green]{result.feedback}[/bold green]"
                f"  [dim]+{score_delta} pts · {ex.id} complete ✅[/dim]\n"
                f"[bold cyan]🎓 Key Takeaway:[/bold cyan] {ex.key_takeaway}"
            )
        else:
            if self._tracker:
                self._tracker.record(ex.id, passed=False, hint_level=self.hint_level)
            self._set_feedback(f"[bold red]{result.feedback}[/bold red]")

        # Populate result table
        dt: DataTable = self.query_one("#result-table", DataTable)
        dt.clear(columns=True)
        df = result.student_df if result.student_df is not None else pd.DataFrame()
        if df.empty:
            return
        for col in df.columns:
            dt.add_column(str(col), key=col)
        for _, row in df.head(200).iterrows():
            dt.add_row(*[str(v) if v is not None else "NULL" for v in row])

    # ── Hint & solution ───────────────────────────────────────────────────────

    def action_show_hint(self) -> None:
        self._show_hint()

    @on(Button.Pressed, "#btn-hint")
    def on_hint_pressed(self) -> None:
        self._show_hint()

    def _show_hint(self) -> None:
        ex = self.current_exercise
        if ex is None:
            return
        self.hint_level = min(self.hint_level + 1, 2)
        hint    = ex.hint_1 if self.hint_level == 1 else ex.hint_2
        penalty = "−4 pts" if self.hint_level == 1 else "−7 pts"
        self._set_feedback(
            f"[bold yellow]💡  Hint {self.hint_level}  [{penalty} if correct]:[/bold yellow]\n"
            f"{hint}"
        )

    def action_show_solution(self) -> None:
        self._show_solution()

    @on(Button.Pressed, "#btn-solve")
    def on_solve_pressed(self) -> None:
        self._show_solution()

    def _show_solution(self) -> None:
        ex = self.current_exercise
        if ex is None:
            return
        self.hint_level = 2
        editor: TextArea = self.query_one("#sql-editor", TextArea)
        editor.load_text(ex.solution_query.strip())
        self._set_feedback(
            "[bold red]👁  Reference solution loaded — press F5 to verify it.[/bold red]"
        )

    # ── Navigation ────────────────────────────────────────────────────────────

    def action_next_exercise(self) -> None:
        self._navigate(+1)

    def action_prev_exercise(self) -> None:
        self._navigate(-1)

    def _navigate(self, direction: int) -> None:
        if self.current_exercise is None:
            if EXERCISES:
                self.current_exercise = EXERCISES[0]
            return
        idx = next(
            (i for i, e in enumerate(EXERCISES) if e.id == self.current_exercise.id), 0
        )
        self.current_exercise = EXERCISES[(idx + direction) % len(EXERCISES)]

    # ── Score bar ─────────────────────────────────────────────────────────────

    def _refresh_score_bar(self) -> None:
        score     = self._tracker.total_score()     if self._tracker else 0
        completed = self._tracker.completed_count() if self._tracker else 0
        total     = len(EXERCISES)
        max_score = total * 10

        modules   = get_ordered_modules()
        mod_parts = []
        for mod in modules:
            short = mod.split("·")[0].strip()
            done  = sum(
                1 for ex in EXERCISES
                if ex.module == mod
                and self._tracker
                and self._tracker.is_completed(ex.id)
            )
            size  = sum(1 for ex in EXERCISES if ex.module == mod)
            mod_parts.append(f"M{short}: [cyan]{done}/{size}[/cyan]")

        self.query_one("#score-bar", Static).update(
            f"[bold]{self.student_name}[/bold]"
            f"  {'  '.join(mod_parts)}"
            f"  ·  Score: [green]{score}[/green]/[dim]{max_score}[/dim] pts"
            f"  [{completed}/{total} exercises]"
        )

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _set_feedback(self, markup: str) -> None:
        self.query_one("#feedback-label", Label).update(markup)

    # ── Cleanup ───────────────────────────────────────────────────────────────

    def on_unmount(self) -> None:
        self._conn.close()
