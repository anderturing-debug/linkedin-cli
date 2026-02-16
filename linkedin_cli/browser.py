"""Shared Playwright browser context with anti-detection measures.

All commands acquire a browser page through :func:`get_page`, which ensures
a single persistent context is reused (preserving cookies / local-storage)
and applies stealth settings to reduce detection risk.
"""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import TYPE_CHECKING

from playwright.sync_api import sync_playwright, BrowserContext, Page, Playwright

from linkedin_cli.utils import (
    BROWSER_DIR,
    COOKIES_PATH,
    console,
    ensure_config_dir,
    human_delay,
    print_error,
    print_info,
)

if TYPE_CHECKING:
    pass

# ── Viewport pool (common desktop resolutions) ─────────────────────────────
_VIEWPORTS = [
    {"width": 1920, "height": 1080},
    {"width": 1440, "height": 900},
    {"width": 1536, "height": 864},
    {"width": 1366, "height": 768},
    {"width": 1680, "height": 1050},
]

# ── User-Agent pool ────────────────────────────────────────────────────────
_USER_AGENTS = [
    (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
    (
        "Mozilla/5.0 (X11; Linux x86_64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    ),
]


class BrowserManager:
    """Manages a persistent Playwright browser context with stealth settings."""

    def __init__(self, headless: bool = True) -> None:
        self._headless = headless
        self._pw: Playwright | None = None
        self._context: BrowserContext | None = None
        self._page: Page | None = None

    # ── Lifecycle ───────────────────────────────────────────────────────
    def start(self) -> Page:
        """Launch (or reuse) the browser and return a ready page."""
        ensure_config_dir()

        if self._page and not self._page.is_closed():
            return self._page

        self._pw = sync_playwright().start()

        viewport = random.choice(_VIEWPORTS)
        user_agent = random.choice(_USER_AGENTS)

        self._context = self._pw.chromium.launch_persistent_context(
            user_data_dir=str(BROWSER_DIR),
            headless=self._headless,
            viewport=viewport,
            user_agent=user_agent,
            locale="en-US",
            timezone_id="America/New_York",
            color_scheme="light",
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-features=IsolateOrigins,site-per-process",
                "--disable-infobars",
                "--no-first-run",
            ],
            ignore_default_args=["--enable-automation"],
        )

        # Apply stealth patches
        self._apply_stealth(self._context)

        # Restore cookies if available
        self._load_cookies()

        self._page = self._context.pages[0] if self._context.pages else self._context.new_page()
        return self._page

    def stop(self) -> None:
        """Save cookies and close everything."""
        self._save_cookies()
        if self._context:
            self._context.close()
        if self._pw:
            self._pw.stop()
        self._page = None
        self._context = None
        self._pw = None

    # ── Cookie management ───────────────────────────────────────────────
    def _save_cookies(self) -> None:
        if not self._context:
            return
        try:
            cookies = self._context.cookies()
            COOKIES_PATH.write_text(json.dumps(cookies, indent=2))
        except Exception:
            pass  # non-critical

    def _load_cookies(self) -> None:
        if not self._context or not COOKIES_PATH.exists():
            return
        try:
            cookies = json.loads(COOKIES_PATH.read_text())
            self._context.add_cookies(cookies)
        except Exception:
            pass

    # ── Stealth ─────────────────────────────────────────────────────────
    @staticmethod
    def _apply_stealth(context: BrowserContext) -> None:
        """Inject JavaScript patches to hide automation signals."""
        stealth_js = """
        // Remove webdriver flag
        Object.defineProperty(navigator, 'webdriver', { get: () => undefined });

        // Fake plugins
        Object.defineProperty(navigator, 'plugins', {
            get: () => [1, 2, 3, 4, 5],
        });

        // Fake languages
        Object.defineProperty(navigator, 'languages', {
            get: () => ['en-US', 'en'],
        });

        // Chrome runtime stub
        window.chrome = { runtime: {} };

        // Permissions query override
        const originalQuery = window.navigator.permissions.query;
        window.navigator.permissions.query = (parameters) =>
            parameters.name === 'notifications'
                ? Promise.resolve({ state: Notification.permission })
                : originalQuery(parameters);
        """
        context.add_init_script(stealth_js)

    # ── Helpers ─────────────────────────────────────────────────────────
    def is_logged_in(self) -> bool:
        """Check whether the current session appears authenticated."""
        if not self._page:
            return False
        try:
            cookies = self._context.cookies("https://www.linkedin.com") if self._context else []
            return any(c["name"] == "li_at" for c in cookies)
        except Exception:
            return False

    @property
    def page(self) -> Page:
        if self._page is None or self._page.is_closed():
            return self.start()
        return self._page


# ── Module-level singleton ──────────────────────────────────────────────────
_manager: BrowserManager | None = None


def get_browser(headless: bool = True) -> BrowserManager:
    """Return the shared :class:`BrowserManager` singleton."""
    global _manager
    if _manager is None:
        _manager = BrowserManager(headless=headless)
    return _manager
