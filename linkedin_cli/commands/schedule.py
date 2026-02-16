"""Schedule posts for future publication."""

from __future__ import annotations

from datetime import datetime

from rich.table import Table

from linkedin_cli.commands.post import create_post
from linkedin_cli.storage import Storage
from linkedin_cli.utils import console, parse_datetime, print_error, print_info, print_success


def schedule_post(text: str, at: str, image: str | None = None) -> bool:
    """Schedule a post for later.

    The post is stored in SQLite and published by the scheduler daemon.

    Args:
        text: Post body.
        at: When to publish (``YYYY-MM-DD HH:MM`` or relative like ``+2h``).
        image: Optional image path.

    Returns:
        ``True`` if the post was queued.
    """
    try:
        scheduled_at = parse_datetime(at)
    except ValueError as exc:
        print_error(str(exc))
        return False

    if scheduled_at <= datetime.now():
        print_error("Scheduled time must be in the future.")
        return False

    db = Storage()
    post_id = db.add_scheduled_post(text, scheduled_at, image)
    print_success(
        f"Post #{post_id} scheduled for {scheduled_at.strftime('%Y-%m-%d %H:%M')}"
    )
    print_info("Run `linkedin schedule --run` to start the scheduler daemon.")
    return True


def list_scheduled() -> None:
    """Display all scheduled posts."""
    db = Storage()
    posts = db.list_scheduled_posts()

    if not posts:
        print_info("No scheduled posts.")
        return

    table = Table(title="Scheduled Posts", show_lines=True)
    table.add_column("ID", style="bold cyan")
    table.add_column("Status", style="bold")
    table.add_column("Scheduled At")
    table.add_column("Text Preview", max_width=50)

    status_colors = {"pending": "yellow", "done": "green", "failed": "red"}

    for p in posts:
        color = status_colors.get(p["status"], "white")
        table.add_row(
            str(p["id"]),
            f"[{color}]{p['status']}[/{color}]",
            p["scheduled_at"],
            (p["text"][:47] + " …") if len(p["text"]) > 50 else p["text"],
        )

    console.print(table)


def run_scheduler() -> None:
    """Start the APScheduler loop that publishes pending posts.

    This blocks until interrupted (Ctrl-C).
    """
    try:
        from apscheduler.schedulers.blocking import BlockingScheduler
    except ImportError:
        print_error("APScheduler not installed. Run: pip install apscheduler")
        return

    scheduler = BlockingScheduler()
    print_info("Scheduler started. Press Ctrl-C to stop.")

    def _check_and_publish() -> None:
        db = Storage()
        pending = db.get_pending_posts()
        for post in pending:
            print_info(f"Publishing scheduled post #{post['id']} …")
            success = create_post(post["text"], post.get("image_path"))
            if success:
                db.mark_post_done(post["id"])
            else:
                db.mark_post_failed(post["id"])

    scheduler.add_job(_check_and_publish, "interval", minutes=1, id="publisher")
    _check_and_publish()  # run once immediately

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print_info("Scheduler stopped.")
