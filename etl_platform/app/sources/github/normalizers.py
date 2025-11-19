"""Data normalization functions for GitHub records."""
from typing import Dict, Any, Optional
from datetime import datetime


def safe_get(data: Dict[str, Any], key: str, default: Any = None) -> Any:
    """Safely get value from dictionary."""
    return data.get(key, default)


def parse_datetime(value: Any) -> Optional[datetime]:
    """Parse datetime from ISO format."""
    if not value:
        return None

    if isinstance(value, datetime):
        return value

    if isinstance(value, str):
        # GitHub uses ISO 8601 format
        try:
            # Remove 'Z' suffix and parse
            value = value.rstrip("Z")
            return datetime.fromisoformat(value)
        except ValueError:
            return None

    return None


def normalize_repository(raw: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize GitHub repository record.

    Args:
        raw: Raw repository data from GitHub API

    Returns:
        Normalized repository dictionary
    """
    owner = safe_get(raw, "owner", {})

    normalized = {
        "repo_id": safe_get(raw, "id"),
        "name": safe_get(raw, "name"),
        "full_name": safe_get(raw, "full_name"),
        "owner_login": owner.get("login"),
        "owner_type": owner.get("type"),
        "description": safe_get(raw, "description"),
        "url": safe_get(raw, "url"),
        "html_url": safe_get(raw, "html_url"),
        "homepage": safe_get(raw, "homepage"),
        "language": safe_get(raw, "language"),
        "private": safe_get(raw, "private", False),
        "fork": safe_get(raw, "fork", False),
        "archived": safe_get(raw, "archived", False),
        "disabled": safe_get(raw, "disabled", False),
        "stars_count": safe_get(raw, "stargazers_count", 0),
        "watchers_count": safe_get(raw, "watchers_count", 0),
        "forks_count": safe_get(raw, "forks_count", 0),
        "open_issues_count": safe_get(raw, "open_issues_count", 0),
        "size_kb": safe_get(raw, "size", 0),
        "created_at": parse_datetime(safe_get(raw, "created_at")),
        "updated_at": parse_datetime(safe_get(raw, "updated_at")),
        "pushed_at": parse_datetime(safe_get(raw, "pushed_at")),
        "topics": safe_get(raw, "topics"),
    }

    # Store remaining fields as flexible attributes
    excluded_keys = {
        "id", "name", "full_name", "owner", "description", "url", "html_url",
        "homepage", "language", "private", "fork", "archived", "disabled",
        "stargazers_count", "watchers_count", "forks_count", "open_issues_count",
        "size", "created_at", "updated_at", "pushed_at", "topics",
    }
    attributes = {k: v for k, v in raw.items() if k not in excluded_keys}
    normalized["attributes"] = attributes if attributes else None

    return normalized


def normalize_commit(
    raw: Dict[str, Any],
    repo_id: Optional[int] = None,
    repo_full_name: Optional[str] = None,
) -> Dict[str, Any]:
    """Normalize GitHub commit record.

    Args:
        raw: Raw commit data from GitHub API
        repo_id: Repository ID
        repo_full_name: Repository full name

    Returns:
        Normalized commit dictionary
    """
    commit_data = safe_get(raw, "commit", {})
    author_data = commit_data.get("author", {})
    committer_data = commit_data.get("committer", {})
    author_user = safe_get(raw, "author", {})
    stats = safe_get(raw, "stats", {})
    files = safe_get(raw, "files", [])

    normalized = {
        "commit_sha": safe_get(raw, "sha"),
        "repo_id": repo_id,
        "repo_full_name": repo_full_name,
        "message": commit_data.get("message"),
        "author_name": author_data.get("name"),
        "author_email": author_data.get("email"),
        "author_login": author_user.get("login") if author_user else None,
        "committer_name": committer_data.get("name"),
        "committer_email": committer_data.get("email"),
        "additions": stats.get("additions", 0),
        "deletions": stats.get("deletions", 0),
        "total_changes": stats.get("total", 0),
        "files_changed": len(files),
        "commit_date": parse_datetime(committer_data.get("date")),
        "author_date": parse_datetime(author_data.get("date")),
    }

    # Extract parent commit SHAs
    parents = safe_get(raw, "parents", [])
    normalized["parent_shas"] = [p.get("sha") for p in parents] if parents else None

    # Store remaining fields as flexible attributes
    excluded_keys = {
        "sha", "commit", "author", "committer", "stats", "files", "parents", "url",
    }
    attributes = {k: v for k, v in raw.items() if k not in excluded_keys}
    normalized["attributes"] = attributes if attributes else None

    return normalized
