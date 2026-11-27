"""Wspolne polaczenie do Redisa, zeby nie kopiowac tego samego w kazdym pliku."""

import os

import redis
from dotenv import load_dotenv

load_dotenv()


def get_redis() -> redis.Redis:
    # decode_responses=True -> dostaje str zamiast bytes
    return redis.Redis(
        host=os.getenv("REDIS_HOST"),
        port=int(os.getenv("REDIS_PORT", 6379)),
        username=os.getenv("REDIS_USERNAME"),
        password=os.getenv("REDIS_PW"),
        decode_responses=True,
    )


def wyczysc(r: redis.Redis, wzorzec: str) -> None:
    # scan_iter zamiast keys() - keys blokuje serwer przy duzej bazie
    klucze = list(r.scan_iter(match=wzorzec))
    if klucze:
        r.delete(*klucze)
