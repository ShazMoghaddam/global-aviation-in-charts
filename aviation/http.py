"""A polite, cached HTTP client for the open data sources.

- One request at a time, with a short pause between requests, so we never load a provider's servers.
- Every response is cached under data/raw/ (git-ignored), so re-runs are fast and offline-friendly.
  Delete a cached file, or pass refresh=True, to download it again.
- Requests carry a User-Agent that names this project and links to the repo.
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from urllib.parse import urlsplit

import requests

from .config import RAW, USER_AGENT

RETRY_STATUSES = {429, 500, 502, 503, 504}


class Fetcher:
    def __init__(
        self,
        cache_dir: Path = RAW,
        min_interval: float = 0.5,
        max_retries: int = 4,
        timeout: float = 180.0,
    ) -> None:
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT, "Accept-Encoding": "gzip, deflate"})
        self.cache_dir = cache_dir
        self.min_interval = min_interval
        self.max_retries = max_retries
        self.timeout = timeout
        self._last_request = 0.0

    def cache_path(self, url: str) -> Path:
        return self.cache_dir / cache_key(url)

    def get_bytes(self, url: str, refresh: bool = False) -> bytes:
        path = self.cache_path(url)
        if path.exists() and not refresh:
            return path.read_bytes()
        content = self._download(url)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".part")
        tmp.write_bytes(content)
        tmp.replace(path)
        return content

    def get_json(self, url: str, refresh: bool = False):
        return json.loads(self.get_bytes(url, refresh=refresh))

    def get_text(self, url: str, refresh: bool = False) -> str:
        return self.get_bytes(url, refresh=refresh).decode("utf-8", errors="replace")

    def _download(self, url: str) -> bytes:
        for attempt in range(self.max_retries + 1):
            wait = self.min_interval - (time.monotonic() - self._last_request)
            if wait > 0:
                time.sleep(wait)
            self._last_request = time.monotonic()
            try:
                resp = self.session.get(url, timeout=self.timeout)
            except requests.RequestException:
                if attempt == self.max_retries:
                    raise
                time.sleep(2**attempt)
                continue
            if resp.status_code == 200:
                return resp.content
            if resp.status_code in RETRY_STATUSES and attempt < self.max_retries:
                time.sleep(min(60, 2 ** (attempt + 1)))
                continue
            resp.raise_for_status()
        raise RuntimeError(f"Failed to fetch {url}")


def cache_key(url: str) -> str:
    """Readable cache path: host/path, with a short hash when there is a query string.

    A path ending in "/" is a folder-style page, so it is stored as "index" inside that folder;
    otherwise the page and the pages beneath it would need the same name as a file and a folder.
    """
    parts = urlsplit(url)
    path = parts.path.lstrip("/")
    if not path or path.endswith("/"):
        path += "index"
    if parts.query:
        digest = hashlib.sha256(parts.query.encode()).hexdigest()[:12]
        path = f"{path}__{digest}"
    return f"{parts.netloc}/{path}"
