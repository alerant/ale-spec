<!-- Forrás-jegyzet: a fájlírás és az összetett shell-parancsok alakja. Egyes futtatók
     (például egy CI-ben, engedélylistával futó ágens) a shell-átirányítást semmilyen
     szabállyal nem engedik, és az elutasított lépést csendben kihagyják. A blokk
     platformfüggetlen — eszköznév nem kerülhet bele, mert ugyanez a szöveg települ minden
     platformra. A feltételes alak azért kell, mert a beemelők közt read-only ágens is van.
     Egy helyen szerkeszd. -->
**Fájlírás és shell-parancsok.** Ha fájlt írsz vagy módosítasz (riportot, naplót, kimenetet, egy státusz-sort), a fájl-író vagy a szerkesztő eszközzel tedd, ne shell-paranccsal (`>`, `>>`, `tee`, heredoc, `sed -i`): egyes futtatók engedélylistája ezt nem engedi, és a lépés csendben kimarad. A `/dev/null`-ba irányítás és a `2>&1` rendben van. Összetett parancsot (`&&`, `||`, `|`) csak akkor írj, ha minden tagja egyszerű parancs — olvasó parancs, `cd`, a keret scriptje vagy a projekt teszt-parancsa —, mert az engedélylista tagonként illeszt; a parancs-behelyettesítést (`$(…)`) és az alhéjat (`( … )`) kerüld — egy kapcsoló értékét (például egy időbélyeget) egy külön hívás kimenetéből írd be. Egy fájl vagy mappa meglétét `ls`-sel nézd, ne `test`-tel vagy `[ … ]`-vel: egyes futtatók a `test`-et szabállyal sem engedik.
