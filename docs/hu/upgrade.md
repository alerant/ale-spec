# Frissítés, eltávolítás, hibaelhárítás

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

A telepítő platformonként fájllistát vezet a keret telepített fájljairól (a platform mappájában álló `alespec-install.json`, sha256-tal). Ebből látja újratelepítéskor, mit módosítottál helyben, mi nem a kereté, és mi szűnt meg a forrásból; ebből dolgozik az eltávolítás és a `/as-version --verify` is. A részletes viselkedés az [Installáció](installation.md#újratelepítés-a-fájllista-a-módosított-és-az-ütköző-fájlok) oldalon áll; ez az oldal a gyakori teendőket és a megállások okát gyűjti egy helyre.

## Mit szeretnél?

A parancsok a keret forrás-mappájából futnak (ahová az ale-spec repót klónoztad); Windowson a `.\install.ps1` ugyanezekkel a kapcsolókkal, PowerShell-alakban (`-Platform`, `-Path`, `-Force`, `-Uninstall`).

| mit szeretnél | parancs | mikor |
|---|---|---|
| frissíteni egy újabb kiadásra | `git checkout v<X.Y.Z>` a keret forrásában, majd `./install.sh --platform <név> --path <projekt>` | ha a `/as-version --check` újabb kiadást jelez; a változatlan keretfájlok kérdés nélkül frissülnek |
| a régi formátumú `conventions.md`-t átvezetni | `/as-project-setup frissítés` | egy főverzió-váltás után, ha a fázis belépője „régi formátumú `conventions.md`” miatt megáll: a meglévő értékek egy táblában, a javasolt új alakkal (a deploy-állapotok literáljai, a sablon-alakú ágnév, a megszűnt mezők törlése, a hiányzó nem-mag szakaszok `undecided` javaslattal; a `3`-as formátumtól a két Sonar-mező: `Sonar mode` → `Sonar mode in cycle` az értékével, `Sonar in CI` → `Sonar mode in CI`, a `container` → `local`, és a `sonar` sor a `{sonar_url}` / `{sonar_key}` helyőrzővel; a `4`-es formátumtól a `## Teszt-riportolás` tábla `Futtatási kategóriák` oszlopa, soronként javasolva az eszközből és az artefaktumból — a projekt saját, kézzel bővített táblájánál is, például egy `Fázis` oszlopossal: a `Fázis` cella a javaslat segítsége, az oszlop törlődik), egy jóváhagyással; a próbák csak a megváltozott sorokra futnak |
| a régi, farkos kötött mezőértéket (például `Merge típusa: merge commit, hogy …`) rendbe tenni | `/as-project-setup frissítés` | frissítés után, ha a fázis belépője a kötött mező értékén áll meg: a javasolt értéket egy jóváhagyással írja, a megjegyzést a mező alatti külön sorba; a jóváhagyásra váró javaslat a `.alespec-requests/conventions-pending.md`-ben megmarad, a belépő jelzi, és a `frissítés` onnan folytat |
| még egy platformot telepíteni ugyanabba a projektbe | `./install.sh --platform <másik> --path <projekt>` | bármikor; a közös keretfájlokon (`.alespec-*/README.md`, `.ci/*.sh`) nem jelez ütközést. A Codex és az Antigravity közös `.agents/skills/` mappát használ: a kettőből egy projektbe egy való |
| ellenőrizni, ép-e a telepítés | `/as-version --verify` | furcsa viselkedés után, vagy újratelepítés előtt: kiírja a hiányzó és a helyben módosított keretfájlokat |
| megnézni, van-e újabb kiadás | `/as-version --check` | bármikor; hálózatot kér, és csak tájékoztat |
| eltávolítani egy platformot | `./install.sh --uninstall --platform <név> --path <projekt>` | a változatlan keretfájlok törlődnek; a módosítottak, a projekt fájljai és a titkok tiltása maradnak |
| platformot váltani | `./install.sh --uninstall --platform <régi> --path <projekt>`, majd `./install.sh --platform <új> --path <projekt>` | ha a csapat másik ágensre tér át; a ciklusok (`specs/`) és a beállítások (`.alespec-*`) maradnak |

A Codex CLI a skillt `$as-<név>` alakban hívja (`$as-version --verify`); a többi platform `/as-<név>` alakban.

## Hibaelhárítás

Ez a szakasz a telepítő megállásaié; a fázisok és a scriptek megállásait (és a kimenetükben látott azonosítókat) a [Hibaelhárítás](troubleshooting.md) oldal gyűjti.

| tünet | ok | teendő |
|---|---|---|
| „Helyben módosított keretfájlok: nem interaktív módban nem írom felül őket.” | a keret egy fájlját (skill, subagent, script, `.alespec-*/README.md`, `.ci/*.sh`) helyben módosítottad, és a telepítés nem interaktív | futtasd interaktívan, és döntsd el: felülírod mindet, vagy megtartod mindet (a többi fájl frissül); vagy add meg a `--force`-ot, ha a módosítás elveszhet |
| „Ütköző fájlok: a keret a projekt saját fájljait nem írja felül, --force mellett sem.” | a keret egyik helyén egy olyan fájl áll, amelyet nem a keret telepített (pl. egy saját `.claude/agents/as-reviewer.md`) | nevezd át a saját fájlt (a keret fájljai `as-` előtagúak, egy előtag nélküli név nem ütközik), vagy futtasd a telepítőt interaktívan, és hagyd ki — a keret többi része települ |
| „Régi telepítés (nincs fájllista): töröld a fenti keret-mappákat, majd telepíts újra.” | a platformot egy olyan telepítő telepítette, amely még nem vezetett fájllistát — a nyilvántartásban nincs fájllista, vagy nyilvántartás sincs, de a keret mappáiban legalább öt keretfájl áll —, ezért nem látszik, mit módosítottál | ha a kiírt mappákban a projekt saját skilljei vagy ágensei is állnak, előbb mentsd ki őket; töröld a kiírt keret-mappákat (pl. `.claude/agents`, `.claude/skills`, `.claude/scripts`, `.claude/alespec-install.json`; Copilotnál a `.github/instructions/as-*.instructions.md` fájlokat is), és telepíts újra; a `specs/` és a `.alespec-*` mappák érintetlenek. Ha a kimenet egy mappát egy másik telepített platforméként nevez meg (a közös `.agents/skills/`), azt ne töröld. A fölötte álló `Projekt:` sor mutatja, melyik mappát nézte a telepítő — ha nem azt vártad, az 1. lépésben add meg a célmappát (ne Enterrel fogadd el a felkínáltat) |
| a centralizált pipeline megállt a telepítésnél (ütköző fájl vagy régi telepítés) | a pipeline `--force`-szal telepít újra, de a projekt saját fájlját és a régi telepítést a `--force` sem írja felül | egyszeri, helyi teendő: a saját fájl átnevezése, illetve a saját skillek, ágensek kimentése, a régi keret-mappák törlése és egy helyi telepítés — mindkettő commitolva a PR forrás-ágára; a következő futás átmegy ([CICD](centralized-ci.md)) |
| „Eltérő Copilot-modell: megtartom” vagy „Megtartva (a projekt korábban megtartotta)” | a `.github/copilot/settings.json` `model` / `effortLevel` kulcsa nem a keret értéke (olcsóbb munkamenet-modell); a korábban tudatosan megtartott érték a `--force`-os frissítést is túléli | ha a keret értékét kéred (ajánlott, a költség ezen múlik): `--on-copilot-settings overwrite`; ha a projektét: `--on-copilot-settings keep` (tartós) |
| „⚠ Elárvult, helyben módosított keretfájl — megmarad” | a fájl a keret új verziójából megszűnt, de helyben módosítottad | a keret ezután nem tartja nyilván; ha már nem kell, töröld |
| a `/as-version --verify` „hiányzik (egy másik platform telepítése felülírta)” sort ír | a Codex és az Antigravity közös `.agents/skills/` mappájába a másik platform telepítése írt | a saját platform újratelepítése visszahozza a saját változatát; tartósan a kettő közül egy való egy projektbe |
| „Nincs mit eltávolítani” | ehhez a platformhoz nincs telepítés a megadott projektben, és régi, nyilvántartás nélküli telepítés sem (arra a régi telepítés sora áll) | ellenőrizd a `--platform` és a `--path` értékét |
| egy fázis megáll: „a `conventions.md` régi formátumú” | a keret egy főverzió-váltása megváltoztatta a `conventions.md` szerkezetét (a fájl elején nincs vagy régebbi a `Konvenciók formátuma` jelölő), és a keret a régi értékeket nem találgatja | `/as-project-setup frissítés`, utána a megállt fázis újra indítható |
| frissítés után egy fázis megáll: „a `conventions.md` … kötött mezőjének értéke nem megengedett” | a keret a kötött értékű mezőkben (`Merge típusa`, `PR submission` …) már csak az értéket fogadja el, a régi beállítás egy magyarázó farkot írt mellé | `/as-project-setup frissítés` (vagy a kiírt `/as-project-setup <szakasz>`) — egy jóváhagyás; ha a javaslat jóváhagyás nélkül maradt, a belépő első sora jelzi, és ugyanez a parancs onnan folytat |
| Codexben: „Unrecognized command '/as-…'” | a Codex a skillt `$` előtaggal hívja | `$as-<név>` |
