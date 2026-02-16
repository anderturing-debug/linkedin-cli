"""Like a LinkedIn post."""

from __future__ import annotations

from linkedin_cli.browser import get_browser
from linkedin_cli.selectors import LIKE_BUTTON
from linkedin_cli.storage import Storage
from linkedin_cli.utils import (
    MAX_DAILY_ACTIONS,
    human_delay,
    print_error,
    print_info,
    print_success,
)


def like_post(post_url: str) -> bool:
    """Navigate to *post_url* and click the Like button.

    Args:
        post_url: Full LinkedIn post URL.

    Returns:
        ``True`` on success.
    """
    db = Storage()
    if db.actions_today() >= MAX_DAILY_ACTIONS:
        print_error("Daily action limit reached. Try again tomorrow.")
        return False

    bm = get_browser(headless=True)
    try:
        page = bm.start()

        if not bm.is_logged_in():
            print_error("Not logged in. Run `linkedin auth login` first.")
            bm.stop()
            return False

        print_info(f"Opening post: {post_url}")
        page.goto(post_url, wait_until="domcontentloaded")
        human_delay(3, 5)

        like_btn = page.locator(LIKE_BUTTON).first
        like_btn.click()
        human_delay(1, 3)

        db.log_action("like", post_url)
        print_success("Post liked!")
        bm.stop()
        return True

    except Exception as exc:
        print_error(f"Failed to like post: {exc}")
        bm.stop()
        return False
