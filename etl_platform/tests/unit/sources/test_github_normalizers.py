"""Tests for GitHub normalizers."""
import pytest
from datetime import datetime

from app.sources.github.normalizers import (
    normalize_repository,
    normalize_commit,
    parse_datetime,
)


class TestParseDateTime:
    """Tests for parse_datetime function."""

    def test_parse_github_format(self):
        """Test parsing GitHub datetime format."""
        result = parse_datetime("2024-01-15T10:30:00Z")
        assert isinstance(result, datetime)
        assert result.year == 2024
        assert result.month == 1
        assert result.day == 15

    def test_parse_none(self):
        """Test parsing None."""
        result = parse_datetime(None)
        assert result is None


class TestNormalizeRepository:
    """Tests for normalize_repository function."""

    def test_normalize_basic_repository(self):
        """Test normalizing a basic repository."""
        raw = {
            "id": 12345,
            "name": "my-repo",
            "full_name": "user/my-repo",
            "owner": {
                "login": "user",
                "type": "User",
            },
            "description": "My awesome repo",
            "language": "Python",
            "stargazers_count": 100,
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-15T10:30:00Z",
        }

        result = normalize_repository(raw)

        assert result["repo_id"] == 12345
        assert result["name"] == "my-repo"
        assert result["full_name"] == "user/my-repo"
        assert result["owner_login"] == "user"
        assert result["owner_type"] == "User"
        assert result["description"] == "My awesome repo"
        assert result["language"] == "Python"
        assert result["stars_count"] == 100

    def test_normalize_with_flags(self):
        """Test normalizing repository with boolean flags."""
        raw = {
            "id": 12345,
            "name": "my-repo",
            "full_name": "user/my-repo",
            "owner": {"login": "user"},
            "private": True,
            "fork": False,
            "archived": True,
        }

        result = normalize_repository(raw)

        assert result["private"] is True
        assert result["fork"] is False
        assert result["archived"] is True


class TestNormalizeCommit:
    """Tests for normalize_commit function."""

    def test_normalize_basic_commit(self):
        """Test normalizing a basic commit."""
        raw = {
            "sha": "abc123def456",
            "commit": {
                "message": "Fix bug",
                "author": {
                    "name": "John Doe",
                    "email": "john@example.com",
                    "date": "2024-01-15T10:30:00Z",
                },
                "committer": {
                    "name": "John Doe",
                    "email": "john@example.com",
                    "date": "2024-01-15T10:30:00Z",
                },
            },
            "stats": {
                "additions": 10,
                "deletions": 5,
                "total": 15,
            },
            "files": [{"filename": "file1.py"}, {"filename": "file2.py"}],
        }

        result = normalize_commit(raw, repo_id=123, repo_full_name="user/repo")

        assert result["commit_sha"] == "abc123def456"
        assert result["repo_id"] == 123
        assert result["repo_full_name"] == "user/repo"
        assert result["message"] == "Fix bug"
        assert result["author_name"] == "John Doe"
        assert result["author_email"] == "john@example.com"
        assert result["additions"] == 10
        assert result["deletions"] == 5
        assert result["total_changes"] == 15
        assert result["files_changed"] == 2

    def test_normalize_with_author_user(self):
        """Test normalizing commit with GitHub user info."""
        raw = {
            "sha": "abc123",
            "commit": {
                "author": {"name": "John", "email": "john@example.com"},
                "committer": {"name": "John", "email": "john@example.com"},
            },
            "author": {
                "login": "johndoe",
            },
            "stats": {},
            "files": [],
        }

        result = normalize_commit(raw)

        assert result["author_login"] == "johndoe"
