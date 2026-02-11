import sqlite3
from typing import Annotated

from fastapi import APIRouter, HTTPException, status, Depends, Request
from fastapi.responses import RedirectResponse

from app.config import Settings, get_settings
from app.db import get_db_connection
from app.repository import LinkRepository
from app.schemas import ShortenResponse, ShortenRequest, UpdateRequest
from app.service import InvalidUrlError, CodeAlreadyExistsError, UrlShortenerService, build_short_url

router = APIRouter(
    prefix="/url",
    tags=["Url"],
)


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/shorten", response_model=ShortenResponse, status_code=status.HTTP_201_CREATED)
def shorten(
    request: Request,
    payload: Annotated[ShortenRequest, Depends()],
    db: Annotated[sqlite3.Connection, Depends(get_db_connection)],
    settings: Annotated[Settings, Depends(get_settings)],
):
    try:
        repo = LinkRepository(db)
        serv = UrlShortenerService(repo, settings.code_length)
        res = serv.create(url=payload.url, custom_code=payload.custom_code)
        short_url = build_short_url(str(request.base_url), res.code)
    except InvalidUrlError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))
    except CodeAlreadyExistsError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))

    return ShortenResponse(
        code=res.code,
        long_url=res.url,
        short_url=short_url,
    )


@router.get("/{code}")
def redirect(
    code: str,
    db: Annotated[sqlite3.Connection, Depends(get_db_connection)],
    settings: Annotated[Settings, Depends(get_settings)],
):
    repo = LinkRepository(db)
    serv = UrlShortenerService(repo, settings.code_length)
    url = serv.resolve(code)

    if url is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Code not found")
    return RedirectResponse(url=url, status_code=status.HTTP_302_FOUND)


@router.put("/{code}")
def update(
    code: str,
    payload: Annotated[UpdateRequest, Depends()],
    db: Annotated[sqlite3.Connection, Depends(get_db_connection)],
    settings: Annotated[Settings, Depends(get_settings)],
):
    try:
        repo = LinkRepository(db)
        serv = UrlShortenerService(repo, settings.code_length)
        ok = serv.update(code, payload.url)
    except InvalidUrlError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Code not found")
    return {"status": "updated", "code": code}


@router.delete("/{code}")
def delete(
    code: str,
    db: Annotated[sqlite3.Connection, Depends(get_db_connection)],
    settings: Annotated[Settings, Depends(get_settings)],
):
    repo = LinkRepository(db)
    serv = UrlShortenerService(repo, settings.code_length)
    ok = serv.delete(code)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Code not found")
    return {"status": "deleted", "code": code}
