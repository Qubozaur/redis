"""Czesc 4: sety (unikalne elementy) i sorted sety (ranking)."""

from polaczenie import get_redis, wyczysc

r = get_redis()
wyczysc(r, "nauka:set:*")
wyczysc(r, "nauka:zset:*")

# ===== SET =====
# tagi artykulow - duplikaty same znikaja
r.sadd("nauka:set:art1", "python", "redis", "bazy", "python")
r.sadd("nauka:set:art2", "redis", "docker", "devops")

print("tagi art1:", r.smembers("nauka:set:art1"))  # kolejnosc losowa!
print("ile tagow art1:", r.scard("nauka:set:art1"))  # 3, nie 4
# sismember zwraca 1/0, nie True/False
print("czy art1 ma 'redis'?", bool(r.sismember("nauka:set:art1", "redis")))

# operacje na zbiorach
print("wspolne:", r.sinter("nauka:set:art1", "nauka:set:art2"))
print("razem:", r.sunion("nauka:set:art1", "nauka:set:art2"))
print("tylko w art1:", r.sdiff("nauka:set:art1", "nauka:set:art2"))

# unikalni odwiedzajacy dzisiaj
for ip in ["1.1.1.1", "2.2.2.2", "1.1.1.1", "3.3.3.3", "2.2.2.2"]:
    r.sadd("nauka:set:odwiedzajacy", ip)
print("unikalnych wizyt:", r.scard("nauka:set:odwiedzajacy"))  # 3

# ===== SORTED SET =====
# kazdy element ma score, Redis trzyma je posortowane
ranking = "nauka:zset:ranking"
r.zadd(ranking, {"kuba": 120, "ola": 340, "bartek": 90, "ania": 210})

# zincrby - gracz zdobyl punkty
r.zincrby(ranking, 150, "kuba")

# top 3 od najwiekszego, z wynikami
print("TOP 3:")
for miejsce, (gracz, pkt) in enumerate(r.zrevrange(ranking, 0, 2, withscores=True), start=1):
    print(f"  {miejsce}. {gracz} - {int(pkt)}")

# ktore miejsce ma bartek (0 = pierwszy)
print("pozycja bartka:", r.zrevrank(ranking, "bartek") + 1)
print("wynik ani:", r.zscore(ranking, "ania"))

# gracze z wynikiem 100..300
print("100-300 pkt:", r.zrangebyscore(ranking, 100, 300))
