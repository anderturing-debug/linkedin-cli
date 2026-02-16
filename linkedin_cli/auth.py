"""Authentication — interactive login flow and session management."""

from __future__ import annotations

from linkedin_cli.browser import get_browser
from linkedin_cli.selectors import (
    FEED_URL,
    LOGGED_IN_INDICATOR,
    LOGIN_PASSWORD_INPUT,
    LOGIN_SUBMIT_BUTTON,
    LOGIN_USERNAME_INPUT,
)
from linkedin_cli.storage import Storage
from linkedin_cli.utils import console, human_delay, print_error, print_info, print_success


def login(headless: bool = False) -> bool:
    """Open a browser window so the user can log in to LinkedIn.

    When *headless* is ``False`` (the default) the user sees the real
    LinkedIn login page and can type their credentials + handle 2FA.
    The session is persisted via the browser profile and cookie storage.

    Returns ``True`` on success.
    """
    bm = get_browser(headless=headless)

    try:
        page = bm.start()
        print_info("Opening LinkedIn login page …")
        page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded")
        human_delay(2, 4)

        # If we're already logged in, skip
        if bm.is_logged_in():
            print_success("Already logged in!")
            bm.stop()
            return True

        console.print(
            "\n[bold yellow]Please log in to LinkedIn in the browser window.[/bold yellow]"
        )
        console.print("[muted]Complete any 2FA prompts if required.[/muted]")
        console.print("[muted]The CLI will detect when you're done.[/muted]\n")

        # Wait for the user to finish logging in (up to 5 minutes)
        try:
            page.wait_for_url("**/feed/**", timeout=300_000)
        except Exception:
            # Fallback: check for the logged-in indicator
            try:
                page.wait_for_selector(LOGGED_IN_INDICATOR, timeout=60_000)
            except Exception:
                print_error("Login timed out. Please try again.")
                bm.stop()
                return False

        human_delay(2, 3)

        if bm.is_logged_in():
            print_success("Login successful! Session saved.")
            Storage().log_action("auth_login")
            bm.stop()
            return True

        print_error("Could not verify login. Please try again.")
        bm.stop()
        return False

    except Exception as exc:
        print_error(f"Login failed: {exc}")
        bm.stop()
        return False


def check_session() -> bool:
    """Return ``True`` if a valid session exists without opening a visible browser."""
    try:
        bm = get_browser(headless=True)
        bm.start()
        logged_in = bm.is_logged_in()
        bm.stop()
        return logged_in
    except Exception:
        return False


def logout() -> None:
    """Clear stored cookies and browser data."""
    from linkedin_cli.utils import COOKIES_PATH, BROWSER_DIR
    import shutil

    if COOKIES_PATH.exists():
        COOKIES_PATH.unlink()
    if BROWSER_DIR.exists():
        shutil.rmtree(BROWSER_DIR, ignore_errors=True)
    print_success("Logged out. Session cleared.")
