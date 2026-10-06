> **🔴 Ha a platform nem ismeri a subagentet** (a hívás azzal tér vissza, hogy ilyen nevű ágens nincs, vagy a név nincs a hívható subagentek között), az **telepítési** hiba, nem futási:
> - a definícióját **ne keresd** a fájlrendszerben (se a projektben, se rajta kívül) — a hívható subagentek listája és a hívás válasza a döntő, egy megtalált fájl ezen nem segít;
> - a subagent promptját **ne írd meg, ne foglald össze, és ne definiáld magad** — ne hozz létre helyette ágenst, és ne olvasd be a definícióját fájlként, hogy továbbadd: a telepített definíció helyett egy kivonat futna, és ez sehol nem látszana;
> - **állj meg**, és mondd meg a felhasználónak egy mondatban (a `<agent>` helyére a hiányzó ágens neve kerül): <!-- INCLUDE:lang/subagent-missing.md#hianyzo-subagent -->
> - a fő ágens átvételét **ennél az ágnál ne ajánld fel**: a hiba a telepítésé, nem a futásé — a futási hibák ágai (újrapróba, átvétel) erre az esetre nem vonatkoznak.
