"""Retrieve sample posts from the JSONPlaceholder REST API."""

import requests


POSTS_URL = "https://jsonplaceholder.typicode.com/posts"


def get_posts(user_id=None):
    """Return post fields from JSONPlaceholder, optionally filtered by user."""
    params = {}
    if user_id is not None:
        params["userId"] = user_id

    try:
        response = requests.get(POSTS_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, list):
            return []
        return [
            {
                "id": post["id"],
                "title": post["title"],
                "body": post["body"],
                "user_id": post["userId"],
            }
            for post in data
        ]
    except (requests.RequestException, ValueError, KeyError, TypeError):
        return []
