> Generált fájl — a telepítő minden futáskor felülírja; a saját jegyzetet tedd másik fájlba.

# `.alespec-tls/` — helyi tanúsítványok a tesztekhez

Ez a mappa a **helyi** tesztek tanúsítványait tartja: egy futásonként generált helyi CA-t és a hozzá tartozó kiszolgáló-tanúsítványokat, amelyekkel a fejlesztett alkalmazás, a mockok és a segédkomponensek helyben is HTTPS-en futnak. A tartalma **soha nem kerül a repóba**: a `.gitignore` a `.alespec-tls/*` szabállyal kizárja, a `README.md` kivételével.

## Mi kerül ide

- `<futás>/ca.pem`, `ca.key` — a futás helyi CA-ja (ezt kell a klienseknek megbízhatónak venniük);
- `<futás>/server.pem`, `server.key` — a kiszolgáló-tanúsítvány a megadott hostnevekre (SAN);
- `<futás>/negative/<eset>/` — a negatív esetek (`expired`, `not-yet-valid`, `wrong-host`, `foreign-ca`), amelyekre a kapcsolatnak **el kell utasítania** a kapcsolódást.

Előállítója: `local-tls.py --hosts <hostnevek> [--negative] [--json]` (a keret scriptjei között). Minden futás új CA-t kap, a régieket a következő futás takarítja.

## Mi nem kerülhet ide

Valódi (nem helyben generált) tanúsítvány vagy kulcs — azok a projekt telepítési forrásaiba (Secret, kulcstár) valók. A `secrets-check.py` a repóban követett privát kulcsot megállítja.
