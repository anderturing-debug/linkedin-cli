"""Shared utilities — delays, rate limiting, output formatting."""

from __future__ import annotations

import random
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

from rich.console import Console
from rich.panel import Panel
from rich.theme import Theme

if TYPE_CHECKING:
    from playwright.sync_api import Page

# ── Rich console with custom theme ─────────────────────────────────────────
THEME = Theme(
    {
        "info": "cyan",
        "success": "bold green",
        "warning": "bold yellow",
        "error": "bold red",
        "muted": "dim",
    }
)
console = Console(theme=THEME)

# ── Paths ───────────────────────────────────────────────────────────────────
CONFIG_DIR = Path.home() / ".linkedin-cli"
DB_PATH = CONFIG_DIR / "linkedin.db"
COOKIES_PATH = CONFIG_DIR / "cookies.json"
BROWSER_DIR = CONFIG_DIR / "browser"

# ── Rate limiting ───────────────────────────────────────────────────────────
MAX_DAILY_ACTIONS = 100


def ensure_config_dir() -> None:
    """Create the config directory tree if it doesn't exist."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    BROWSER_DIR.mkdir(parents=True, exist_ok=True)


# ── Human-like delays ──────────────────────────────────────────────────────
def human_delay(min_s: float = 1.5, max_s: float = 4.0) -> None:
    """Sleep for a random duration to mimic human behaviour."""
    time.sleep(random.uniform(min_s, max_s))


def human_type(page: "Page", selector: str, text: str) -> None:
    """Type text character-by-character with random inter-key delays."""
    element = page.locator(selector)
    element.click()
    for char in text:
        element.type(char, delay=random.randint(30, 120))
    human_delay(0.5, 1.5)


def random_scroll(page: "Page", direction: str = "down", amount: int | None = None) -> None:
    """Scroll the page a random amount in *direction*."""
    px = amount or random.randint(200, 600)
    delta = px if direction == "down" else -px
    page.mouse.wheel(0, delta)
    human_delay(0.8, 2.0)


# ── Output helpers ──────────────────────────────────────────────────────────
def print_success(message: str) -> None:
    console.print(f"[success]✓[/success] {message}")


def print_error(message: str) -> None:
    console.print(f"[error]✗[/error] {message}")


def print_warning(message: str) -> None:
    console.print(f"[warning]⚠[/warning] {message}")


def print_info(message: str) -> None:
    console.print(f"[info]ℹ[/info] {message}")


def print_banner() -> None:
    """Print the app banner."""
    console.print(
        Panel(
            "[bold cyan]linkedin-cli[/bold cyan] — LinkedIn from your terminal",
            border_style="cyan",
            padding=(0, 2),
        )
    )


# ── Date helpers ────────────────────────────────────────────────────────────
def parse_datetime(value: str) -> datetime:
    """Parse a flexible datetime string into a datetime object.

    Supports: ``YYYY-MM-DD HH:MM``, ``YYYY-MM-DDTHH:MM``, and relative
    offsets like ``+2h``, ``+30m``.
    """
    value = value.strip()
    if value.startswith("+"):
        unit = value[-1]
        num = int(value[1:-1])
        if unit == "h":
            return datetime.now() + timedelta(hours=num)
        if unit == "m":
            return datetime.now() + timedelta(minutes=num)
        raise ValueError(f"Unknown relative unit: {unit}")

    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    raise ValueError(f"Cannot parse datetime: {value!r}")
