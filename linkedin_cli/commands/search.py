"""Search LinkedIn for people or posts."""

from __future__ import annotations

from rich.table import Table

from linkedin_cli.browser import get_browser
from linkedin_cli.selectors import (
    SEARCH_RESULT_ITEM,
    SEARCH_RESULT_SUBTITLE,
    SEARCH_RESULT_TITLE,
)
from linkedin_cli.storage import Storage
from linkedin_cli.utils import console, human_delay, print_error, print_info, random_scroll


def search(query: str, category: str = "people", limit: int = 10) -> bool:
    """Search LinkedIn and display results.

    Args:
        query: Search term.
        category: One of ``people``, ``posts``, ``companies``.
        limit: Max results to show.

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

        # Map category to LinkedIn URL filter
        filters = {
            "people": "people",
            "posts": "content",
            "companies": "companies",
        }
        f = filters.get(category, "people")
        url = f"https://www.linkedin.com/search/results/{f}/?keywords={query}"

        print_info(f"Searching for '{query}' in {category} …")
        page.goto(url, wait_until="domcontentloaded")
        human_delay(3, 5)
        random_scroll(page)

        items = page.locator(SEARCH_RESULT_ITEM).all()[:limit]

        if not items:
            print_info("No results found.")
            bm.stop()
            return True

        table = Table(title=f"Search: {query}", show_lines=True, expand=True)
        table.add_column("#", style="bold cyan", width=3)
        table.add_column("Name / Title", style="bold", max_width=30)
        table.add_column("Details", ratio=1)

        for idx, item in enumerate(items, 1):
            try:
                title = item.locator(SEARCH_RESULT_TITLE).first.inner_text(timeout=2000).strip()
            except Exception:
                title = "—"
            try:
                subtitle = (
                    item.locator(SEARCH_RESULT_SUBTITLE).first.inner_text(timeout=2000).strip()
                )
            except Exception:
                subtitle = ""

            table.add_row(str(idx), title, subtitle)

        console.print(table)
        Storage().log_action("search", query)
        bm.stop()
        return True

    except Exception as exc:
        print_error(f"Search failed: {exc}")
        bm.stop()
        return False
