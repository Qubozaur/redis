"""Czesc 6: mini projekt - cache dla wolnej funkcji (cache-aside).

Schemat:
  1. sprawdz w Redisie
  2. jest -> zwroc (cache hit)
  3. nie ma -> policz/pobierz, zapisz z TTL, zwroc (cache miss)
"""

import functools
import json
import time

from polaczenie import get_redis, wyczysc

r = get_redis()
wyczysc(r, "nauka:cache:*")


def cache(ttl: int = 60):
    """Dekorator ktory trzyma wynik funkcji w Redisie przez ttl sekund."""

    def dekorator(func):
        @functools.wraps(func)
        def wrapper(*args):
            # klucz z nazwy funkcji i argumentow
            klucz = f"nauka:cache:{func.__name__}:" + ":".join(map(str, args))

            zapisane = r.get(klucz)
            if zapisane is not None:
                print(f"  [HIT]  {klucz}")
                return json.loads(zapisane)

            print(f"  [MISS] {klucz}")
            wynik = func(*args)
            # Redis trzyma stringi, wiec dict -> JSON
            r.set(klucz, json.dumps(wynik), ex=ttl)
            return wynik

        return wrapper

    return dekorator


@cache(ttl=5)
def pobierz_pogode(miasto: str) -> dict:
    # udaje wolne zapytanie do zewnetrznego API
    time.sleep(1.5)
    return {"miasto": miasto, "temp": 3, "opis": "pochmurno"}


def zmierz(miasto: str) -> None:
    start = time.perf_counter()
    wynik = pobierz_pogode(miasto)
    print(f"  {wynik} w {time.perf_counter() - start:.2f}s")


print("1. pierwsze wywolanie:")
zmierz("Bialystok")

print("2. drugie (powinno byc z cache):")
zmierz("Bialystok")

print("3. inne miasto:")
zmierz("Warszawa")

print("4. czekam az TTL minie...")
time.sleep(5.5)
zmierz("Bialystok")

# --- uniewaznianie ---
# jak dane sie zmienia, trzeba skasowac stary wpis, inaczej
# uzytkownik dostanie nieaktualne dane az do konca TTL
r.delete("nauka:cache:pobierz_pogode:Bialystok")
print("5. po recznym usunieciu:")
zmierz("Bialystok")

wyczysc(r, "nauka:cache:*")
