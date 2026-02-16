"""Comment on a LinkedIn post."""

from __future__ import annotations

from linkedin_cli.browser import get_browser
from linkedin_cli.selectors import COMMENT_BOX, COMMENT_SUBMIT
from linkedin_cli.storage import Storage
from linkedin_cli.utils import (
    MAX_DAILY_ACTIONS,
    human_delay,
    print_error,
    print_info,
    print_success,
)


def add_comment(post_url: str, text: str) -> bool:
    """Navigate to *post_url* and leave a comment.

    Args:
        post_url: Full LinkedIn post URL.
        text: Comment body.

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

        # Focus the comment box
        comment_box = page.locator(COMMENT_BOX).first
        comment_box.click()
        human_delay(1, 2)

        # Type comment
        page.evaluate(
            """(text) => {
                const el = document.querySelector('div.ql-editor[data-placeholder="Add a comment…"]');
                if (el) {
                    el.innerHTML = text;
                    el.dispatchEvent(new Event('input', { bubbles: true }));
                }
            }""",
            text,
        )
        human_delay(1, 2)

        # Submit
        page.click(COMMENT_SUBMIT)
        human_delay(2, 4)

        db.log_action("comment", f"{post_url} | {text[:80]}")
        print_success("Comment posted!")
        bm.stop()
        return True

    except Exception as exc:
        print_error(f"Failed to comment: {exc}")
        bm.stop()
        return False
