# Změny

## 0.1.2

- Pokud měnič nevrátí žádnou použitelnou podporovanou hodnotu, integrace ohlásí neúspěšné načtení. Po obnovení dat pokračuje při dalším dotazu.
- Při částečném výpadku zůstanou dostupné platné hodnoty včetně nuly. Prázdné texty a neplatná čísla se nezamění za měření.
- Chyby připojení a načítání již nepřebírají název zařízení ani původní text výjimky, který může obsahovat místní adresu.

## 0.1.1

- Opakované nastavení stejného měniče aktualizuje ověřeného hostitele i port.
