"""Fetch and display the LinkedIn feed."""

from __future__ import annotations

from rich.table import Table

from linkedin_cli.browser import get_browser
from linkedin_cli.selectors import (
    FEED_POST_AUTHOR,
    FEED_POST_CONTAINER,
    FEED_POST_TEXT,
    FEED_URL,
)
from linkedin_cli.storage import Storage
from linkedin_cli.utils import console, human_delay, print_error, print_info, random_scroll


def show_feed(limit: int = 10) -> bool:
    """Display the most recent feed items.

    Args:
        limit: Maximum number of posts to display.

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

        print_info("Loading feed …")
        page.goto(FEED_URL, wait_until="domcontentloaded")
        human_delay(3, 5)

        # Scroll a couple times to load more posts
        for _ in range(2):
            random_scroll(page)

        posts = page.locator(FEED_POST_CONTAINER).all()[:limit]

        if not posts:
            print_info("No posts found in feed.")
            bm.stop()
            return True

        table = Table(title="LinkedIn Feed", show_lines=True, expand=True)
        table.add_column("#", style="bold cyan", width=3)
        table.add_column("Author", style="bold", max_width=25)
        table.add_column("Post Preview", ratio=1)

        for idx, post in enumerate(posts, 1):
            try:
                author = post.locator(FEED_POST_AUTHOR).first.inner_text(timeout=2000)
            except Exception:
                author = "Unknown"

            try:
                text = post.locator(FEED_POST_TEXT).first.inner_text(timeout=2000)
                text = text[:200] + " …" if len(text) > 200 else text
            except Exception:
                text = "[no text]"

            table.add_row(str(idx), author.strip(), text.strip())

        console.print(table)
        Storage().log_action("feed_view")
        bm.stop()
        return True

    except Exception as exc:
        print_error(f"Failed to load feed: {exc}")
        bm.stop()
        return False
