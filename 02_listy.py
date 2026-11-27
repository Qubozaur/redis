"""Czesc 2: listy - uporzadkowane, mozna dodawac z obu stron."""

from polaczenie import get_redis, wyczysc

r = get_redis()
wyczysc(r, "nauka:list:*")

klucz = "nauka:list:zakupy"

# RPUSH dodaje na koniec, LPUSH na poczatek
r.rpush(klucz, "mleko", "chleb", "jajka")
r.lpush(klucz, "kawa")
# LRANGE 0 -1 = cala lista
print("lista:", r.lrange(klucz, 0, -1))  # kawa, mleko, chleb, jajka
print("dlugosc:", r.llen(klucz))
print("pierwszy:", r.lindex(klucz, 0), "| ostatni:", r.lindex(klucz, -1))

# --- kolejka FIFO: wrzucam na koniec, zdejmuje z poczatku ---
kolejka = "nauka:list:zadania"
for nr in range(1, 4):
    r.rpush(kolejka, f"wyslij_maila_{nr}")

while (zadanie := r.lpop(kolejka)) is not None:
    print("przetwarzam:", zadanie)

# BLPOP czeka az cos przyjdzie (tu max 1s), zwraca (klucz, wartosc) albo None
print("blpop na pustej:", r.blpop(kolejka, timeout=1))

# --- stos LIFO: push i pop z tej samej strony ---
stos = "nauka:list:historia"
for strona in ["/", "/produkty", "/produkty/42"]:
    r.lpush(stos, strona)
print("cofnij ->", r.lpop(stos))  # /produkty/42

# --- "ostatnie N" - LPUSH + LTRIM ---
# np. 5 ostatnich wyszukiwan uzytkownika
ostatnie = "nauka:list:wyszukiwania"
for fraza in ["redis", "python", "docker", "kubernetes", "fastapi", "postgres", "uv"]:
    r.lpush(ostatnie, fraza)
    r.ltrim(ostatnie, 0, 4)  # zostaw tylko indeksy 0..4
print("5 ostatnich:", r.lrange(ostatnie, 0, -1))
