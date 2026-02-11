import datetime as dt
import logging
import secrets
import string
from dataclasses import dataclass
from urllib.parse import urlparse

from app.exceptions import InvalidUrlError, CodeAlreadyExistsError
from app.repository import LinkRepository

logger = logging.getLogger("url_shortener")

BASE62_ALPHABET = string.digits + string.ascii_letters  # 0-9a-zA-Z


def validate_url(raw: str) -> str:
    raw = raw.strip()
    if not raw:
        raise InvalidUrlError("URL is empty")
    p = urlparse(raw)
    if p.scheme not in {"http", "https"}:
        raise InvalidUrlError("Only http/https URLs are allowed")
    if not p.netloc:
        raise InvalidUrlError("URL must include host")
    return raw


def generate_code(length: int) -> str:
    return "".join(secrets.choice(BASE62_ALPHABET) for _ in range(length))


def build_short_url(base_url: str, code: str) -> str:
    base = base_url.rstrip("/")
    return base + "/" + code


@dataclass(frozen=True)
class CreateResult:
    code: str
    url: str
    created_at: str


class UrlShortenerService:
    def __init__(self, repo: LinkRepository, code_length: int = 7):
        self.repo = repo
        self.code_length = code_length

    def create(self, url: str, custom_code: str | None = None) -> CreateResult:
        url = validate_url(url)
        created_at = dt.datetime.now(dt.timezone.utc).isoformat()

        if custom_code:
            code = custom_code.strip()
            if not code:
                raise InvalidUrlError("custom_code is empty")
            if not all(ch in BASE62_ALPHABET for ch in code):
                raise InvalidUrlError("custom_code must be base62: [0-9a-zA-Z]")
            if self.repo.exists(code):
                raise CodeAlreadyExistsError("custom_code is already taken")
            self.repo.insert(code=code, url=url, created_at=created_at)
            logger.info("shorten_created custom=1 code=%s url=%s", code, url)
            return CreateResult(code=code, url=url, created_at=created_at)

        for attempt in range(10):
            code = generate_code(self.code_length)
            if not self.repo.exists(code):
                self.repo.insert(code=code, url=url, created_at=created_at)
                logger.info("shorten_created custom=0 code=%s url=%s", code, url)
                return CreateResult(code=code, url=url, created_at=created_at)
            logger.warning("shorten_collision attempt=%s code=%s", attempt + 1, code)

        raise RuntimeError("Failed to generate unique code after several attempts")

    def resolve(self, code: str) -> str | None:
        link = self.repo.get(code)
        if link is None:
            return None
        self.repo.increment_hits(code)
        logger.info("redirect code=%s hits=%s", code, link.hits + 1)
        return link.url

    def update(self, code: str, url: str) -> bool:
        url = validate_url(url)
        ok = self.repo.update_url(code, url)
        logger.info("update code=%s ok=%s url=%s", code, ok, url)
        return ok

    def delete(self, code: str) -> bool:
        ok = self.repo.delete(code)
        logger.info("delete code=%s ok=%s", code, ok)
        return ok
