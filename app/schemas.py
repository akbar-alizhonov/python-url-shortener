from pydantic import BaseModel


class ShortenRequest(BaseModel):
    url: str
    custom_code: str | None = None


class ShortenResponse(BaseModel):
    code: str
    long_url: str
    short_url: str


class UpdateRequest(BaseModel):
    url: str
