"""Tests for auth module."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from linkedin_cli.auth import check_session


class TestCheckSession:
    @patch("linkedin_cli.auth.get_browser")
    def test_returns_false_when_not_logged_in(self, mock_get_browser: MagicMock) -> None:
        mock_bm = MagicMock()
        mock_bm.is_logged_in.return_value = False
        mock_get_browser.return_value = mock_bm
        assert check_session() is False

    @patch("linkedin_cli.auth.get_browser")
    def test_returns_true_when_logged_in(self, mock_get_browser: MagicMock) -> None:
        mock_bm = MagicMock()
        mock_bm.is_logged_in.return_value = True
        mock_get_browser.return_value = mock_bm
        assert check_session() is True

    @patch("linkedin_cli.auth.get_browser")
    def test_returns_false_on_exception(self, mock_get_browser: MagicMock) -> None:
        mock_get_browser.side_effect = RuntimeError("browser crash")
        assert check_session() is False
