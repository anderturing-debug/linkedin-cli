"""Export LinkedIn connections to CSV."""

from __future__ import annotations

import csv
from pathlib import Path

from rich.table import Table

from linkedin_cli.browser import get_browser
from linkedin_cli.selectors import (
    CONNECTION_CARD,
    CONNECTION_LINK,
    CONNECTION_NAME,
    CONNECTION_OCCUPATION,
    CONNECTIONS_URL,
)
from linkedin_cli.storage import Storage
from linkedin_cli.utils import console, human_delay, print_error, print_info, print_success, random_scroll


def export_connections(output: str = "connections.csv", limit: int = 500) -> bool:
    """Scrape connections list and export to CSV.

    Args:
        output: Output file path.
        limit: Maximum number of connections to scrape.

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

        print_info("Loading connections …")
        page.goto(CONNECTIONS_URL, wait_until="domcontentloaded")
        human_delay(3, 5)

        # Scroll to load more connections
        connections: list[dict[str, str]] = []
        seen: set[str] = set()

        with console.status("[bold cyan]Scraping connections …") as status:
            for scroll_round in range(limit // 10 + 1):
                cards = page.locator(CONNECTION_CARD).all()

                for card in cards:
                    try:
                        name = card.locator(CONNECTION_NAME).first.inner_text(timeout=2000).strip()
                        if name in seen:
                            continue
                        seen.add(name)

                        try:
                            headline = (
                                card.locator(CONNECTION_OCCUPATION)
                                .first.inner_text(timeout=2000)
                                .strip()
                            )
                        except Exception:
                            headline = ""

                        try:
                            link = (
                                card.locator(CONNECTION_LINK)
                                .first.get_attribute("href", timeout=2000)
                            )
                            profile_url = f"https://www.linkedin.com{link}" if link else ""
                        except Exception:
                            profile_url = ""

                        connections.append(
                            {"name": name, "headline": headline, "profile_url": profile_url}
                        )
                    except Exception:
                        continue

                status.update(f"[bold cyan]Scraped {len(connections)} connections …")

                if len(connections) >= limit:
                    break

                random_scroll(page)

        if not connections:
            print_info("No connections found.")
            bm.stop()
            return True

        # Write CSV
        out_path = Path(output)
        with out_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["name", "headline", "profile_url"])
            writer.writeheader()
            writer.writerows(connections)

        # Cache in DB
        db = Storage()
        db.clear_connections_cache()
        for c in connections:
            db.cache_connection(c["name"], c["headline"], c["profile_url"])

        print_success(f"Exported {len(connections)} connections to {out_path}")

        # Show preview
        table = Table(title="Connections Preview", show_lines=True)
        table.add_column("Name", style="bold")
        table.add_column("Headline")
        for c in connections[:10]:
            table.add_row(c["name"], c["headline"])
        if len(connections) > 10:
            table.add_row("…", f"and {len(connections) - 10} more")
        console.print(table)

        db.log_action("connections_export", str(len(connections)))
        bm.stop()
        return True

    except Exception as exc:
        print_error(f"Failed to export connections: {exc}")
        bm.stop()
        return False
