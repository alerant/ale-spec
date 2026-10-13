#!/usr/bin/env bash
# ALESPEC-SKELETON — ez a sor jelzi a keretnek, hogy a hook még váz. Kitöltéskor töröld.
#
# .alespec-hooks/sandbox.sh — a próba-telepítés hookja.
#
# A PROJEKT fájlja: a telepítő csak akkor hozza létre ezt a vázat, ha nincs meg,
# és meglévőt soha nem ír felül. A kitöltését a projekt-beállítás
# (`/as-project-setup deploy`) vázolja fel a projekt saját telepítő készletéből.
#
# Ki hívja, mikor: a validálás teljes köre (helyben és a PR körében) és a PR
# nélküli ciklusvég javító hurka, ha a ciklus a telepítést érinti, és a
# `conventions.md` `Próba-telepítés állapota` mezője `ready` (a módja `sandbox` vagy
# `local-cluster`).
# A hívás sorrendje: down → up → smoke → (bukáskor) diag → down.
#
# Bemenet (környezeti változók, a keret állítja be):
#   AS_CYCLE       a ciklus mappájának neve (pl. cycle-07-order-export)
#   AS_VERSION     a telepítendő verzió (a validálásban ciklus-címke, a ciklusvég
#                  hurkában a léptetett verzió)
#   AS_DIAG_DIR    ide mentsd a bukás okát (diag)
#   AS_RESULT_DIR  ide írd a smoke eredményét (lehetőleg JUnit XML)
#   AS_CI_RUN      `1`, ha a PR körében, CI-ben fut
#   A titkok a `.alespec-secrets/` mappából: a keret betölti őket a környezetbe.
#
# Alparancsok:
#   up     a próba-készlet futásidejű előállítása a VÉGLEGES telepítő készletből
#          (a nevekben a ciklus neve és egy homokozó-utótag, a verzió), telepítés a
#          próba-célba (homokozó vagy helyi klaszter), az indulás megvárása.
#          A közös fejlesztői környezet futó példányát NEM cseréli.
#   smoke  a próba-példány smoke-tesztje (legalább az indulás és a health-check),
#          az eredmény az AS_RESULT_DIR-be.
#   diag   a bukás okának mentése az AS_DIAG_DIR-be: a példány logja, a cél-környezet
#          eseményei, a generált készlet, és egy `deploy-snapshot.md` — a környezeti
#          változók és a csatolt konfigurációs / titok-források NEVEI és KULCSAI,
#          értékek nélkül.
#   down   a próba-példány lebontása; idempotens (a megszakadt futás maradékára is).
#
# Kilépési kód minden alparancsra:
#   0  rendben
#   1  bukott (a telepítés, az indulás vagy a smoke — kód- vagy konfigurációs hiba;
#      a javító hurokba megy)
#   3  nincs kitöltve (ez a váz)
#   4  környezeti hiba (a próba-cél nem érhető el, hiányzó eszköz vagy hozzáférés —
#      megállás, nem javító ágens)
#
# Titok ide nem kerül: a hook a `.alespec-secrets/` mappából olvas.

set -u

case "${1:-}" in
  up|smoke|diag|down)
    echo "sandbox.sh: a hook még nincs kitöltve (váz) — a kitöltése: /as-project-setup deploy" >&2
    exit 3
    ;;
  *)
    echo "használat: sandbox.sh up|smoke|diag|down" >&2
    exit 2
    ;;
esac
