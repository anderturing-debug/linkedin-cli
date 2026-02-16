"""Tests for the storage layer."""

from __future__ import annotations

import tempfile
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from linkedin_cli.storage import Storage


@pytest.fixture()
def db(tmp_path: Path) -> Storage:
    """Create a temporary database for testing."""
    return Storage(db_path=tmp_path / "test.db")


class TestActionTracking:
    def test_log_and_count_actions(self, db: Storage) -> None:
        assert db.actions_today() == 0
        db.log_action("post", "test post")
        db.log_action("like", "some-url")
        assert db.actions_today() == 2

    def test_action_with_no_detail(self, db: Storage) -> None:
        db.log_action("feed_view")
        assert db.actions_today() == 1


class TestScheduledPosts:
    def test_add_and_list(self, db: Storage) -> None:
        future = datetime.now() + timedelta(hours=1)
        post_id = db.add_scheduled_post("Hello world", future)
        assert post_id is not None

        posts = db.list_scheduled_posts()
        assert len(posts) == 1
        assert posts[0]["text"] == "Hello world"
        assert posts[0]["status"] == "pending"

    def test_pending_not_due(self, db: Storage) -> None:
        future = datetime.now() + timedelta(hours=1)
        db.add_scheduled_post("Future post", future)
        assert db.get_pending_posts() == []

    def test_pending_due(self, db: Storage) -> None:
        past = datetime.now() - timedelta(minutes=5)
        db.add_scheduled_post("Due post", past)
        pending = db.get_pending_posts()
        assert len(pending) == 1

    def test_mark_done(self, db: Storage) -> None:
        past = datetime.now() - timedelta(minutes=5)
        pid = db.add_scheduled_post("Done post", past)
        db.mark_post_done(pid)
        assert db.get_pending_posts() == []

    def test_mark_failed(self, db: Storage) -> None:
        past = datetime.now() - timedelta(minutes=5)
        pid = db.add_scheduled_post("Fail post", past)
        db.mark_post_failed(pid)
        posts = db.list_scheduled_posts()
        assert posts[0]["status"] == "failed"

    def test_with_image(self, db: Storage) -> None:
        future = datetime.now() + timedelta(hours=1)
        db.add_scheduled_post("Img post", future, "/tmp/photo.jpg")
        posts = db.list_scheduled_posts()
        assert posts[0]["image_path"] == "/tmp/photo.jpg"


class TestAnalyticsCache:
    def test_cache_and_retrieve(self, db: Storage) -> None:
        db.cache_analytics("https://linkedin.com/post/1", views=100, likes=5, comments=2)
        cached = db.get_cached_analytics()
        assert len(cached) == 1
        assert cached[0]["views"] == 100

    def test_limit(self, db: Storage) -> None:
        for i in range(5):
            db.cache_analytics(f"post-{i}", views=i)
        assert len(db.get_cached_analytics(limit=3)) == 3


class TestConnectionsCache:
    def test_cache_and_clear(self, db: Storage) -> None:
        db.cache_connection("Alice", "Engineer", "https://linkedin.com/in/alice")
        db.cache_connection("Bob", "Designer", "https://linkedin.com/in/bob")
        assert len(db.get_cached_connections()) == 2

        db.clear_connections_cache()
        assert len(db.get_cached_connections()) == 0
