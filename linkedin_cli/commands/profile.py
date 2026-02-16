"""View a LinkedIn profile."""

from __future__ import annotations

from rich.panel import Panel
from rich.table import Table

from linkedin_cli.browser import get_browser
from linkedin_cli.selectors import (
    PROFILE_ABOUT,
    PROFILE_EXPERIENCE,
    PROFILE_HEADLINE,
    PROFILE_LOCATION,
    PROFILE_NAME,
)
from linkedin_cli.storage import Storage
from linkedin_cli.utils import console, human_delay, print_error, print_info


def show_profile(username: str) -> bool:
    """Fetch and display profile information for *username*.

    Args:
        username: LinkedIn public profile slug (e.g. ``johndoe``).

    Returns:
        ``True`` on success.
    """
    bm = get_browser(headless=True)
    try:
        page = bm.start()

        if not bm.is_logged_in():
            print_error("Not logged in. Run `linkedin auth login` first.")
            bm.stop()
            return False

        url = f"https://www.linkedin.com/in/{username}/"
        print_info(f"Loading profile: {username}")
        page.goto(url, wait_until="domcontentloaded")
        human_delay(3, 5)

        # Extract fields
        def _safe_text(selector: str) -> str:
            try:
                return page.locator(selector).first.inner_text(timeout=3000).strip()
            except Exception:
                return "—"

        name = _safe_text(PROFILE_NAME)
        headline = _safe_text(PROFILE_HEADLINE)
        location = _safe_text(PROFILE_LOCATION)
        about = _safe_text(PROFILE_ABOUT)

        # Build output
        console.print()
        console.print(
            Panel(
                f"[bold]{name}[/bold]\n"
                f"[cyan]{headline}[/cyan]\n"
                f"[muted]📍 {location}[/muted]",
                title="Profile",
                border_style="cyan",
                padding=(1, 2),
            )
        )

        if about and about != "—":
            console.print(
                Panel(about, title="About", border_style="dim", padding=(1, 2))
            )

        # Experience
        try:
            exp_items = page.locator(PROFILE_EXPERIENCE).all()[:5]
            if exp_items:
                table = Table(title="Experience", show_lines=True)
                table.add_column("Role", style="bold")
                table.add_column("Details")
                for item in exp_items:
                    text = item.inner_text(timeout=2000).strip()
                    lines = text.split("\n")
                    role = lines[0] if lines else "—"
                    details = " · ".join(lines[1:4]) if len(lines) > 1 else ""
                    table.add_row(role, details)
                console.print(table)
        except Exception:
            pass

        Storage().log_action("profile_view", username)
        bm.stop()
        return True

    except Exception as exc:
        print_error(f"Failed to load profile: {exc}")
        bm.stop()
        return False
