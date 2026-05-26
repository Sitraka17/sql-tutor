"""
welcome.py
Splash/login screen shown to each student before the main tutor loads.
Collects the student name (returned as the screen's dismiss value).
"""
from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Center, Vertical
from textual.screen import Screen
from textual.widgets import Button, Input, Label, Static

CSS = """
WelcomeScreen {
    align: center middle;
    background: $surface;
}
#welcome-box {
    width: 62;
    height: auto;
    background: $surface-darken-1;
    border: double $primary;
    padding: 2 4;
}
#welcome-logo {
    text-align: center;
    color: $accent;
    text-style: bold;
    margin-bottom: 1;
}
#welcome-title {
    text-align: center;
    text-style: bold;
    margin-bottom: 0;
}
#welcome-sub {
    text-align: center;
    color: $text-muted;
    margin-bottom: 2;
}
#welcome-modules {
    color: $text-muted;
    margin-bottom: 2;
    padding: 1 0;
    border: solid $primary-darken-2;
    text-align: center;
}
#name-label { margin-bottom: 0; }
#name-input { margin-bottom: 1; }
#btn-start {
    width: 100%;
    background: $success-darken-1;
    text-style: bold;
}
"""

MODULES_TEXT = """\
[bold cyan]I[/bold cyan] · Market Data & Trade Ledgers
[bold cyan]II[/bold cyan] · Risk Metrics & Market Microstructure
[bold cyan]III[/bold cyan] · Alpha Research & Signal Generation
[bold cyan]IV[/bold cyan] · Macroeconomic Intelligence & Econometrics"""


class WelcomeScreen(Screen[str]):
    """
    Initial screen shown in web mode.
    Dismisses with the student's name so SQLTutorApp can initialise.
    """

    CSS = CSS

    def compose(self) -> ComposeResult:
        with Center():
            with Vertical(id="welcome-box"):
                yield Static("🎓  Durham Business School", id="welcome-logo", markup=True)
                yield Static(
                    "[bold]SQL Tutor — MSc Quantitative Finance[/bold]",
                    id="welcome-title",
                    markup=True,
                )
                yield Static(
                    "[dim]18 exercises · 4 modules · DuckDB in-process engine[/dim]",
                    id="welcome-sub",
                    markup=True,
                )
                yield Static(MODULES_TEXT, id="welcome-modules", markup=True)
                yield Label("Your name:", id="name-label")
                yield Input(placeholder="e.g.  Alice Chen", id="name-input")
                yield Button("Start Learning  →", id="btn-start")

    def on_mount(self) -> None:
        self.query_one("#name-input", Input).focus()

    def on_button_pressed(self, _event: Button.Pressed) -> None:
        self._submit()

    def on_input_submitted(self, _event: Input.Submitted) -> None:
        self._submit()

    def _submit(self) -> None:
        name = self.query_one("#name-input", Input).value.strip()
        self.dismiss(name or "student")
