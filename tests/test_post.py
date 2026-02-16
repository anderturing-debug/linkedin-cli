"""Tests for post command."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from linkedin_cli.commands.post import create_post


class TestCreatePost:
    @patch("linkedin_cli.commands.post.get_browser")
    @patch("linkedin_cli.commands.post.Storage")
    def test_rejects_when_rate_limited(
        self, mock_storage_cls: MagicMock, mock_get_browser: MagicMock
    ) -> None:
        mock_db = MagicMock()
        mock_db.actions_today.return_value = 100
        mock_storage_cls.return_value = mock_db
        assert create_post("test") is False

    @patch("linkedin_cli.commands.post.get_browser")
    @patch("linkedin_cli.commands.post.Storage")
    def test_rejects_when_not_logged_in(
        self, mock_storage_cls: MagicMock, mock_get_browser: MagicMock
    ) -> None:
        mock_db = MagicMock()
        mock_db.actions_today.return_value = 0
        mock_storage_cls.return_value = mock_db

        mock_bm = MagicMock()
        mock_bm.is_logged_in.return_value = False
        mock_get_browser.return_value = mock_bm

        assert create_post("test") is False
