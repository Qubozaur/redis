"""Czesc 1: stringi - najprostszy typ, klucz -> wartosc."""

import time

from polaczenie import get_redis, wyczysc

r = get_redis()
wyczysc(r, "nauka:str:*")

# zwykly SET / GET
r.set("nauka:str:imie", "Kuba")
print("GET imie:", r.get("nauka:str:imie"))

# nieistniejacy klucz zwraca None, nie rzuca wyjatku
print("GET brak:", r.get("nauka:str:nie_ma"))

# --- wygasanie (TTL) ---
# ex = sekundy, px = milisekundy
r.set("nauka:str:kod_sms", "4821", ex=3)
print("TTL kod_sms:", r.ttl("nauka:str:kod_sms"))  # ~3
time.sleep(3.5)
print("po 3.5s:", r.get("nauka:str:kod_sms"))  # None, wygasl

# ttl() zwraca -1 gdy klucz nie ma wygasania, -2 gdy klucza nie ma
print("TTL imie:", r.ttl("nauka:str:imie"))
print("TTL brak:", r.ttl("nauka:str:nie_ma"))

# --- liczniki ---
# INCR jest atomowy, wiec dwa procesy na raz nie zgubia inkrementacji
r.set("nauka:str:odslony", 0)
for _ in range(5):
    r.incr("nauka:str:odslony")
r.incrby("nauka:str:odslony", 10)
r.decr("nauka:str:odslony")
print("odslony:", r.get("nauka:str:odslony"))  # 14 (ale jako str!)

# INCR na kluczu ktorego nie ma -> traktuje jak 0
print("incr nowego:", r.incr("nauka:str:nowy_licznik"))  # 1

# --- SET NX: ustaw tylko jesli nie istnieje ---
# przydatne np. jako prosty lock
pierwszy = r.set("nauka:str:lock", "proces-A", nx=True, ex=10)
drugi = r.set("nauka:str:lock", "proces-B", nx=True, ex=10)
print("lock A:", pierwszy, "| lock B:", drugi)  # True | None
print("kto ma lock:", r.get("nauka:str:lock"))

# --- wiele naraz ---
r.mset({"nauka:str:a": "1", "nauka:str:b": "2", "nauka:str:c": "3"})
print("MGET:", r.mget("nauka:str:a", "nauka:str:b", "nauka:str:x"))  # x -> None

# wszystko w Redisie to tak naprawde stringi/bajty
print("typ:", r.type("nauka:str:odslony"))
