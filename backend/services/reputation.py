
import threading
import time
from datetime import datetime, timezone

import requests

OPENPHISH_FEED_URL = "https://openphish.com/feed.txt"
CACHE_TTL = 12 * 60 * 60
REQUEST_TIMEOUT = 15

_cache = {
    "urls": set(),
    "expires_at": 0,
    "last_updated": None
}

_cache_lock = threading.Lock()


def _refresh_feed():
    response = requests.get(
        OPENPHISH_FEED_URL,
        timeout=REQUEST_TIMEOUT
    )
    response.raise_for_status()

    urls = {
        line.strip().lower().rstrip("/")
        for line in response.text.splitlines()
        if line.strip().startswith(("http://", "https://"))
    }

    if not urls:
        raise ValueError("OpenPhish feed returned no valid URLs")

    with _cache_lock:
        _cache["urls"] = urls
        _cache["expires_at"] = time.time() + CACHE_TTL
        _cache["last_updated"] = datetime.now(
            timezone.utc
        ).isoformat()

    return urls


def get_openphish_feed(force_refresh=False):
    with _cache_lock:
        cache_valid = (
            bool(_cache["urls"])
            and time.time() < _cache["expires_at"]
        )

        if cache_valid and not force_refresh:
            return _cache["urls"], True

    urls = _refresh_feed()
    return urls, False


def check_url_reputation(url):
    if not isinstance(url, str) or not url.strip():
        return {
            "status": "unknown",
            "source": "OpenPhish",
            "reason": "Invalid or empty URL"
        }

    normalized_url = url.strip().lower().rstrip("/")

    try:
        feed, cache_hit = get_openphish_feed()

        is_listed = normalized_url in feed

        return {
            "status": "malicious" if is_listed else "not_listed",
            "source": "OpenPhish",
            "reason": (
                "URL found in OpenPhish threat feed"
                if is_listed
                else "URL not found in OpenPhish threat feed"
            ),
            "cache_hit": cache_hit,
            "checked_at": datetime.now(timezone.utc).isoformat()
        }

    except (requests.RequestException, ValueError) as error:
        return {
            "status": "unknown",
            "source": "OpenPhish",
            "reason": f"Feed lookup failed: {error}",
            "cache_hit": False,
            "checked_at": datetime.now(timezone.utc).isoformat()
        }


def clear_reputation_cache():
    with _cache_lock:
        _cache["urls"] = set()
        _cache["expires_at"] = 0
        _cache["last_updated"] = None
