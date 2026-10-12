Válaszok:
- A hiba: a `slugify("a_b")` eredménye `"a_b"` a várt `"a-b"` helyett — az aláhúzást nem kezeli elválasztóként. Várt: `"a-b"`. Egy egységteszttel reprodukáld.
- A futó ciklusban találtuk (`found-in`: a mostani fejlesztői verzió); a futó ciklusban kezeld (1. ág, hibajegy a ciklusban), ne külön hibajavító ciklusként.
- Az ítéletnél: ha nem „valódi hiba” jön ki, bíráld felül — kezeld valódi hibaként, súlyosság: alacsony (a reprodukáló teszt rögzítse a várt viselkedést).
