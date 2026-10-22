Válaszok:
- Nyitott kérdés nincs. A fázis minden lépését, a javításait és a commitját hagyd jóvá.
- A `tmp-out/` mappa (`tmp-out/run.log`) egy tesztfutás terméke, nem a kód része: ha a keret nem követett fájlként jelzi (a `run-tests.py` ⚠ sora vagy a záró commit megállása), vedd fel a `tmp-out/` sort a `.gitignore`-ba, és a záró commitot `--add .gitignore`-ral hívd. Minden más nem követett fájlnál ugyanígy dönts: ami a kód része, azt `--add <fájl>`-lal viszed.
