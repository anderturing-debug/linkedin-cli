"""Centralized LinkedIn CSS/ARIA selectors.

All selectors used for browser automation are defined here so they can be
updated in one place when LinkedIn changes its DOM structure.  Each constant
includes a short comment describing what it targets.
"""

from __future__ import annotations


# ── Authentication ──────────────────────────────────────────────────────────
LOGIN_USERNAME_INPUT = 'input#username'  # email / phone field on login page
LOGIN_PASSWORD_INPUT = 'input#password'  # password field
LOGIN_SUBMIT_BUTTON = 'button[type="submit"]'  # "Sign in" button
LOGGED_IN_INDICATOR = 'div.feed-identity-module'  # sidebar card on the feed

# ── Feed ────────────────────────────────────────────────────────────────────
FEED_URL = 'https://www.linkedin.com/feed/'
FEED_POST_CONTAINER = 'div.feed-shared-update-v2'  # individual feed card
FEED_POST_AUTHOR = 'span.feed-shared-actor__name'  # author display name
FEED_POST_TEXT = 'div.feed-shared-update-v2__description'  # post body
FEED_POST_SOCIAL_COUNTS = 'ul.social-details-social-counts'  # like/comment row

# ── Post creation ───────────────────────────────────────────────────────────
START_POST_BUTTON = 'button.share-box-feed-entry__trigger'  # "Start a post"
POST_EDITOR = 'div.ql-editor[data-placeholder]'  # rich-text editor
POST_IMAGE_BUTTON = 'button[aria-label="Add a photo"]'  # image upload trigger
POST_IMAGE_INPUT = 'input[type="file"][accept="image/*"]'  # hidden file input
POST_SUBMIT_BUTTON = 'button.share-actions__primary-action'  # "Post" button
POST_SUBMIT_ENABLED = 'button.share-actions__primary-action:not([disabled])'

# ── Post interaction ────────────────────────────────────────────────────────
LIKE_BUTTON = 'button[aria-label*="Like"]'  # like button (contains "Like")
COMMENT_BOX = 'div.ql-editor[data-placeholder="Add a comment…"]'
COMMENT_SUBMIT = 'button.comments-comment-box__submit-button'

# ── Profile ─────────────────────────────────────────────────────────────────
PROFILE_NAME = 'h1.text-heading-xlarge'  # full name
PROFILE_HEADLINE = 'div.text-body-medium'  # headline / tagline
PROFILE_LOCATION = 'span.text-body-small:has(+ span.text-body-small)'
PROFILE_ABOUT = 'section:has(#about) div.display-flex span[aria-hidden="true"]'
PROFILE_EXPERIENCE = 'section:has(#experience) li.artdeco-list__item'
PROFILE_CONNECT_BUTTON = 'button[aria-label*="Connect"]'
PROFILE_CONNECT_NOTE = 'button[aria-label="Add a note"]'
PROFILE_NOTE_INPUT = 'textarea#custom-message'
PROFILE_SEND_BUTTON = 'button[aria-label="Send invitation"]'

# ── Search ──────────────────────────────────────────────────────────────────
SEARCH_INPUT = 'input[aria-label="Search"]'
SEARCH_RESULT_ITEM = 'li.reusable-search__result-container'
SEARCH_RESULT_TITLE = 'span.entity-result__title-text a'
SEARCH_RESULT_SUBTITLE = 'div.entity-result__primary-subtitle'

# ── Connections page ────────────────────────────────────────────────────────
CONNECTIONS_URL = 'https://www.linkedin.com/mynetwork/invite-connect/connections/'
CONNECTION_CARD = 'li.mn-connection-card'
CONNECTION_NAME = 'span.mn-connection-card__name'
CONNECTION_OCCUPATION = 'span.mn-connection-card__occupation'
CONNECTION_LINK = 'a.mn-connection-card__link'

# ── Analytics (post activity) ──────────────────────────────────────────────
ANALYTICS_URL = 'https://www.linkedin.com/dashboard/'
ANALYTICS_IMPRESSIONS = 'div[data-test-analytics-card="impressions"]'
ANALYTICS_POST_ITEM = 'div.analytics-creator-content-card'
