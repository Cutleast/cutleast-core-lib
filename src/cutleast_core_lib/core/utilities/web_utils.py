"""
Copyright (c) Cutleast
"""

from pathlib import Path

from requests import HTTPError, Response, get

from cutleast_core_lib.core.utilities.exceptions import Non200HttpError
from cutleast_core_lib.core.utilities.hash import sha256_hash

from ..cache.cache import Cache

WEB_CACHE_FOLDER: Path = Path("web_cache")
"""The subfolder for downloaded content within the cache folder."""

WEB_CACHE_MAX_AGE: int = 60 * 60 * 24
"""The time in seconds after which cached content is downloaded again."""


@Cache.persistent_cache(
    cache_subfolder=WEB_CACHE_FOLDER,
    id_generator=lambda url: sha256_hash(url.encode("utf8")),
    max_age=WEB_CACHE_MAX_AGE,
)
def get_raw_web_content(url: str) -> bytes:
    """
    Fetches raw content from the given URL. The result is cached persistently for 24
    hours.

    Args:
        url (str): URL to fetch content from.

    Raises:
        Non200HttpError: If the status code is not 200.

    Returns:
        bytes: Raw content of the URL.
    """

    return get_raw_web_content_uncached(url)


def get_raw_web_content_uncached(url: str) -> bytes:
    """
    Fetches raw content from the given URL. The result is not cached.

    Args:
        url (str): URL to fetch content from.

    Raises:
        Non200HttpError: If the status code is not 200.

    Returns:
        bytes: Raw content of the URL.
    """

    res: Response = get(url)

    try:
        res.raise_for_status()
    except HTTPError as ex:
        raise Non200HttpError(url, res.status_code) from ex

    return res.content
