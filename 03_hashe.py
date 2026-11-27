"""Czesc 3: hashe - jak slownik pod jednym kluczem (dobre na obiekty)."""

from polaczenie import get_redis, wyczysc

r = get_redis()
wyczysc(r, "nauka:user:*")

# konwencja nazw: obiekt:id
klucz = "nauka:user:1"

r.hset(klucz, mapping={
    "imie": "Kuba",
    "miasto": "Bialystok",
    "punkty": 0,
})

print("calosc:", r.hgetall(klucz))
print("tylko miasto:", r.hget(klucz, "miasto"))
print("kilka pol:", r.hmget(klucz, ["imie", "punkty", "nie_ma"]))

# zmiana jednego pola bez ruszania reszty
r.hset(klucz, "miasto", "Warszawa")
r.hincrby(klucz, "punkty", 25)
print("po zmianach:", r.hgetall(klucz))

print("czy ma email?", r.hexists(klucz, "email"))
print("pola:", r.hkeys(klucz))
r.hdel(klucz, "miasto")
print("po hdel:", r.hgetall(klucz))

# --- porownanie: hash vs JSON w stringu ---
# w stringu musialbym pobrac cale, sparsowac, zmienic i zapisac
# -> race condition gdy dwa procesy robia to naraz.
# hincrby robi to atomowo po stronie serwera.

# kilku userow
for uid, imie in [(2, "Ola"), (3, "Bartek")]:
    r.hset(f"nauka:user:{uid}", mapping={"imie": imie, "punkty": uid * 10})

for k in sorted(r.scan_iter("nauka:user:*")):
    print(k, "->", r.hgetall(k))

# hgetall na nieistniejacym kluczu -> pusty dict, nie None
print("brak usera:", r.hgetall("nauka:user:999"))
