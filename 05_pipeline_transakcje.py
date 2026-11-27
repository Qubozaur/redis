"""Czesc 5: pipeline i transakcje.

Redis Cloud jest daleko, wiec kazda komenda = jeden round-trip po sieci.
Pipeline wysyla wiele komend naraz i odbiera wszystkie odpowiedzi razem.
"""

import time

import redis

from polaczenie import get_redis, wyczysc

r = get_redis()
wyczysc(r, "nauka:pipe:*")

N = 200

# --- bez pipeline ---
start = time.perf_counter()
for i in range(N):
    r.set(f"nauka:pipe:{i}", i)
bez = time.perf_counter() - start

# --- z pipeline ---
start = time.perf_counter()
pipe = r.pipeline(transaction=False)
for i in range(N):
    pipe.set(f"nauka:pipe:{i}", i)
pipe.execute()
z = time.perf_counter() - start

print(f"{N} x SET bez pipeline: {bez:.2f}s")
print(f"{N} x SET z pipeline:   {z:.2f}s  (~{bez / z:.0f}x szybciej)")

# execute() zwraca liste wynikow w tej samej kolejnosci
pipe = r.pipeline()
pipe.incr("nauka:pipe:licznik")
pipe.incr("nauka:pipe:licznik")
pipe.get("nauka:pipe:licznik")
print("wyniki pipeline:", pipe.execute())  # [1, 2, '2']

# --- transakcja MULTI/EXEC ---
# pipeline(transaction=True) (domyslne) owija komendy w MULTI/EXEC,
# czyli wykonaja sie wszystkie po kolei bez wtracenia innego klienta.
r.set("nauka:pipe:konto:A", 100)
r.set("nauka:pipe:konto:B", 0)

with r.pipeline() as tx:
    tx.decrby("nauka:pipe:konto:A", 30)
    tx.incrby("nauka:pipe:konto:B", 30)
    tx.execute()
print("A:", r.get("nauka:pipe:konto:A"), "B:", r.get("nauka:pipe:konto:B"))


# --- WATCH: optymistyczne blokowanie ---
# problem: chce przelac tylko jesli na koncie jest dosc srodkow.
# MULTI sam nie pozwala odczytac wartosci w srodku, wiec:
# WATCH klucz -> odczyt -> MULTI -> zapis -> EXEC
# jesli ktos zmienil klucz po WATCH, EXEC sie nie wykona (WatchError).
def przelew(z_konta: str, na_konto: str, kwota: int) -> bool:
    with r.pipeline() as tx:
        while True:
            try:
                tx.watch(z_konta)
                saldo = int(tx.get(z_konta))
                if saldo < kwota:
                    tx.unwatch()
                    return False
                tx.multi()
                tx.decrby(z_konta, kwota)
                tx.incrby(na_konto, kwota)
                tx.execute()
                return True
            except redis.WatchError:
                # ktos nam zmienil saldo w miedzyczasie - probujemy jeszcze raz
                continue


print("przelew 50:", przelew("nauka:pipe:konto:A", "nauka:pipe:konto:B", 50))   # True (70 -> 20)
print("przelew 500:", przelew("nauka:pipe:konto:A", "nauka:pipe:konto:B", 500))  # False
print("A:", r.get("nauka:pipe:konto:A"), "B:", r.get("nauka:pipe:konto:B"))

wyczysc(r, "nauka:pipe:*")
