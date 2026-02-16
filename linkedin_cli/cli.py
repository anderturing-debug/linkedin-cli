"""linkedin-cli — LinkedIn from your terminal.

Main Click CLI group and command registration.
"""

from __future__ import annotations

import click

from linkedin_cli import __version__
from linkedin_cli.utils import print_banner, print_error, print_info


@click.group()
@click.version_option(__version__, prog_name="linkedin-cli")
def cli() -> None:
    """LinkedIn from your terminal. 🚀

    Post, comment, connect, search, and analyze — all without leaving the CLI.
    """
    pass


# ── Auth ────────────────────────────────────────────────────────────────────
@cli.group()
def auth() -> None:
    """Manage LinkedIn authentication."""
    pass


@auth.command()
def login() -> None:
    """Open a browser to log in to LinkedIn."""
    print_banner()
    from linkedin_cli.auth import login as do_login

    do_login(headless=False)


@auth.command()
def status() -> None:
    """Check if you have a valid session."""
    from linkedin_cli.auth import check_session

    if check_session():
        print_info("Session is [bold green]active[/bold green].")
    else:
        print_info("No active session. Run `linkedin auth login`.")


@auth.command()
def logout() -> None:
    """Clear stored session and cookies."""
    from linkedin_cli.auth import logout as do_logout

    do_logout()


# ── Post ────────────────────────────────────────────────────────────────────
@cli.command()
@click.argument("text")
@click.option("--image", "-i", type=click.Path(exists=True), help="Attach an image.")
def post(text: str, image: str | None) -> None:
    """Create a LinkedIn post.

    Example: linkedin post "Excited to announce …"
    """
    print_banner()
    from linkedin_cli.commands.post import create_post

    success = create_post(text, image)
    if not success:
        raise SystemExit(1)


# ── Feed ────────────────────────────────────────────────────────────────────
@cli.command()
@click.option("--limit", "-n", default=10, help="Number of posts to show.")
def feed(limit: int) -> None:
    """Show recent posts from your LinkedIn feed."""
    print_banner()
    from linkedin_cli.commands.feed import show_feed

    success = show_feed(limit)
    if not success:
        raise SystemExit(1)


# ── Comment ─────────────────────────────────────────────────────────────────
@cli.command()
@click.argument("post_url")
@click.argument("text")
def comment(post_url: str, text: str) -> None:
    """Comment on a LinkedIn post.

    Example: linkedin comment https://linkedin.com/feed/update/… "Great post!"
    """
    print_banner()
    from linkedin_cli.commands.comment import add_comment

    success = add_comment(post_url, text)
    if not success:
        raise SystemExit(1)


# ── Like ────────────────────────────────────────────────────────────────────
@cli.command()
@click.argument("post_url")
def like(post_url: str) -> None:
    """Like a LinkedIn post.

    Example: linkedin like https://linkedin.com/feed/update/…
    """
    print_banner()
    from linkedin_cli.commands.like import like_post

    success = like_post(post_url)
    if not success:
        raise SystemExit(1)


# ── Profile ─────────────────────────────────────────────────────────────────
@cli.command()
@click.argument("username")
def profile(username: str) -> None:
    """View a LinkedIn profile.

    Example: linkedin profile johndoe
    """
    print_banner()
    from linkedin_cli.commands.profile import show_profile

    success = show_profile(username)
    if not success:
        raise SystemExit(1)


# ── Search ──────────────────────────────────────────────────────────────────
@cli.command()
@click.argument("query")
@click.option(
    "--type",
    "-t",
    "category",
    type=click.Choice(["people", "posts", "companies"]),
    default="people",
    help="What to search for.",
)
@click.option("--limit", "-n", default=10, help="Max results.")
def search(query: str, category: str, limit: int) -> None:
    """Search LinkedIn.

    Example: linkedin search "machine learning engineer" --type people
    """
    print_banner()
    from linkedin_cli.commands.search import search as do_search

    success = do_search(query, category, limit)
    if not success:
        raise SystemExit(1)


# ── Connect ─────────────────────────────────────────────────────────────────
@cli.command()
@click.argument("profile_url")
@click.option("--note", "-m", default=None, help="Personalized note (max 300 chars).")
def connect(profile_url: str, note: str | None) -> None:
    """Send a connection request.

    Example: linkedin connect johndoe --note "Hey, love your work!"
    """
    print_banner()
    from linkedin_cli.commands.connect import send_connection

    success = send_connection(profile_url, note)
    if not success:
        raise SystemExit(1)


# ── Schedule ────────────────────────────────────────────────────────────────
@cli.group()
def schedule() -> None:
    """Schedule posts for later."""
    pass


@schedule.command("add")
@click.argument("text")
@click.option("--at", required=True, help="When to post (YYYY-MM-DD HH:MM or +2h).")
@click.option("--image", "-i", type=click.Path(exists=True), help="Attach an image.")
def schedule_add(text: str, at: str, image: str | None) -> None:
    """Schedule a new post.

    Example: linkedin schedule add "Monday motivation 🚀" --at "2026-02-17 09:00"
    """
    from linkedin_cli.commands.schedule import schedule_post

    schedule_post(text, at, image)


@schedule.command("list")
def schedule_list() -> None:
    """Show all scheduled posts."""
    from linkedin_cli.commands.schedule import list_scheduled

    list_scheduled()


@schedule.command("run")
def schedule_run() -> None:
    """Start the scheduler daemon (blocks until Ctrl-C)."""
    from linkedin_cli.commands.schedule import run_scheduler

    run_scheduler()


# ── Analytics ───────────────────────────────────────────────────────────────
@cli.command()
@click.option("--limit", "-n", default=10, help="Number of posts to show.")
def analytics(limit: int) -> None:
    """Show your recent post performance."""
    print_banner()
    from linkedin_cli.commands.analytics import show_analytics

    success = show_analytics(limit)
    if not success:
        raise SystemExit(1)


# ── Connections ─────────────────────────────────────────────────────────────
@cli.group()
def connections() -> None:
    """Manage your connections."""
    pass


@connections.command("export")
@click.option("--output", "-o", default="connections.csv", help="Output CSV path.")
@click.option("--limit", "-n", default=500, help="Max connections to export.")
def connections_export(output: str, limit: int) -> None:
    """Export your connections to CSV.

    Example: linkedin connections export -o my_network.csv
    """
    print_banner()
    from linkedin_cli.commands.connections import export_connections

    success = export_connections(output, limit)
    if not success:
        raise SystemExit(1)
