"""Fetch and display post analytics."""

from __future__ import annotations

from rich.table import Table

from linkedin_cli.browser import get_browser
from linkedin_cli.selectors import ANALYTICS_POST_ITEM, ANALYTICS_URL
from linkedin_cli.storage import Storage
from linkedin_cli.utils import console, human_delay, print_error, print_info, random_scroll


def show_analytics(limit: int = 10) -> bool:
    """Scrape the analytics dashboard and display post performance.

    Args:
        limit: Maximum posts to show.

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

        print_info("Loading analytics …")
        page.goto(ANALYTICS_URL, wait_until="domcontentloaded")
        human_delay(3, 5)
        random_scroll(page)

        # Try to find analytics cards
        cards = page.locator(ANALYTICS_POST_ITEM).all()[:limit]

        if not cards:
            # Fallback: scrape from the feed's own posts
            print_info("No analytics data found. Showing cached data if available.")
            _show_cached_analytics()
            bm.stop()
            return True

        db = Storage()
        table = Table(title="Post Analytics", show_lines=True, expand=True)
        table.add_column("#", style="bold cyan", width=3)
        table.add_column("Post Preview", ratio=1)
        table.add_column("👁 Views", justify="right")
        table.add_column("👍 Likes", justify="right")
        table.add_column("💬 Comments", justify="right")

        for idx, card in enumerate(cards, 1):
            try:
                text = card.inner_text(timeout=3000).strip()
                lines = text.split("\n")
                preview = lines[0][:60] if lines else "—"

                # Attempt to parse metrics (highly layout-dependent)
                views = _extract_metric(lines, "impression") or _extract_metric(lines, "view")
                likes = _extract_metric(lines, "like") or _extract_metric(lines, "reaction")
                comments = _extract_metric(lines, "comment")

                table.add_row(
                    str(idx),
                    preview,
                    str(views),
                    str(likes),
                    str(comments),
                )

                db.cache_analytics(
                    post_url=f"post-{idx}",
                    views=views,
                    likes=likes,
                    comments=comments,
                )
            except Exception:
                continue

        console.print(table)
        Storage().log_action("analytics_view")
        bm.stop()
        return True

    except Exception as exc:
        print_error(f"Failed to load analytics: {exc}")
        bm.stop()
        return False


def _extract_metric(lines: list[str], keyword: str) -> int:
    """Search text lines for a number near *keyword*."""
    import re

    for line in lines:
        if keyword.lower() in line.lower():
            numbers = re.findall(r"[\d,]+", line)
            if numbers:
                return int(numbers[0].replace(",", ""))
    return 0


def _show_cached_analytics() -> None:
    """Show previously cached analytics data."""
    db = Storage()
    cached = db.get_cached_analytics()

    if not cached:
        print_info("No cached analytics available.")
        return

    table = Table(title="Cached Analytics", show_lines=True, expand=True)
    table.add_column("Post", ratio=1)
    table.add_column("👁 Views", justify="right")
    table.add_column("👍 Likes", justify="right")
    table.add_column("💬 Comments", justify="right")
    table.add_column("Fetched", style="muted")

    for row in cached:
        table.add_row(
            row["post_url"],
            str(row["views"]),
            str(row["likes"]),
            str(row["comments"]),
            row["fetched_at"],
        )

    console.print(table)
