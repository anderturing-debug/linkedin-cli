"""Create a LinkedIn text or image post."""

from __future__ import annotations

from pathlib import Path

from linkedin_cli.browser import get_browser
from linkedin_cli.selectors import (
    FEED_URL,
    POST_EDITOR,
    POST_IMAGE_INPUT,
    POST_SUBMIT_ENABLED,
    START_POST_BUTTON,
)
from linkedin_cli.storage import Storage
from linkedin_cli.utils import (
    MAX_DAILY_ACTIONS,
    console,
    human_delay,
    human_type,
    print_error,
    print_info,
    print_success,
    print_warning,
    random_scroll,
)


def create_post(text: str, image: str | None = None) -> bool:
    """Publish a post to LinkedIn.

    Args:
        text: The post body (plain text; LinkedIn will render line-breaks).
        image: Optional path to an image file to attach.

    Returns:
        ``True`` if the post was published successfully.
    """
    db = Storage()

    # Rate-limit guard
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

        print_info("Navigating to feed …")
        page.goto(FEED_URL, wait_until="domcontentloaded")
        human_delay(3, 5)

        # Open the post composer
        print_info("Opening post editor …")
        page.click(START_POST_BUTTON)
        human_delay(2, 3)

        # Type the post text
        editor = page.locator(POST_EDITOR)
        editor.click()
        human_delay(0.5, 1)

        # Use clipboard paste for multi-line text (more reliable than char-by-char)
        page.evaluate(
            """(text) => {
                const el = document.querySelector('div.ql-editor[data-placeholder]');
                el.innerHTML = text.replace(/\\n/g, '<br>');
                el.dispatchEvent(new Event('input', { bubbles: true }));
            }""",
            text,
        )
        human_delay(1, 2)

        # Attach image if provided
        if image:
            img_path = Path(image).resolve()
            if not img_path.exists():
                print_error(f"Image not found: {img_path}")
                bm.stop()
                return False

            print_info(f"Attaching image: {img_path.name}")
            file_input = page.locator(POST_IMAGE_INPUT)
            file_input.set_input_files(str(img_path))
            human_delay(3, 5)  # wait for upload

        # Submit
        print_info("Publishing …")
        page.wait_for_selector(POST_SUBMIT_ENABLED, timeout=10_000)
        page.click(POST_SUBMIT_ENABLED)
        human_delay(3, 5)

        db.log_action("post", text[:100])
        print_success("Post published!")
        bm.stop()
        return True

    except Exception as exc:
        print_error(f"Failed to create post: {exc}")
        bm.stop()
        return False
