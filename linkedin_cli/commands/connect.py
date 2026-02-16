"""Send a connection request on LinkedIn."""

from __future__ import annotations

from linkedin_cli.browser import get_browser
from linkedin_cli.selectors import (
    PROFILE_CONNECT_BUTTON,
    PROFILE_CONNECT_NOTE,
    PROFILE_NOTE_INPUT,
    PROFILE_SEND_BUTTON,
)
from linkedin_cli.storage import Storage
from linkedin_cli.utils import (
    MAX_DAILY_ACTIONS,
    human_delay,
    print_error,
    print_info,
    print_success,
)


def send_connection(profile_url: str, note: str | None = None) -> bool:
    """Send a connection request to the person at *profile_url*.

    Args:
        profile_url: Full LinkedIn profile URL or username slug.
        note: Optional personalized note (max 300 chars).

    Returns:
        ``True`` on success.
    """
    db = Storage()
    if db.actions_today() >= MAX_DAILY_ACTIONS:
        print_error("Daily action limit reached. Try again tomorrow.")
        return False

    # Normalize URL
    if not profile_url.startswith("http"):
        profile_url = f"https://www.linkedin.com/in/{profile_url}/"

    bm = get_browser(headless=True)
    try:
        page = bm.start()

        if not bm.is_logged_in():
            print_error("Not logged in. Run `linkedin auth login` first.")
            bm.stop()
            return False

        print_info(f"Opening profile: {profile_url}")
        page.goto(profile_url, wait_until="domcontentloaded")
        human_delay(3, 5)

        # Click Connect
        connect_btn = page.locator(PROFILE_CONNECT_BUTTON).first
        connect_btn.click()
        human_delay(1, 3)

        # Add note if provided
        if note:
            if len(note) > 300:
                print_error("Connection note must be 300 characters or fewer.")
                bm.stop()
                return False

            try:
                page.click(PROFILE_CONNECT_NOTE)
                human_delay(1, 2)
                note_input = page.locator(PROFILE_NOTE_INPUT)
                note_input.fill(note)
                human_delay(1, 2)
            except Exception:
                print_info("Could not add note — sending without one.")

        # Send
        page.click(PROFILE_SEND_BUTTON)
        human_delay(2, 4)

        db.log_action("connect", profile_url)
        print_success("Connection request sent!")
        bm.stop()
        return True

    except Exception as exc:
        print_error(f"Failed to send connection request: {exc}")
        bm.stop()
        return False
