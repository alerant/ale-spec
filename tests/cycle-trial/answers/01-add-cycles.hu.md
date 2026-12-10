Válaszok:
- Hozd létre az LLD 5. szakaszának három ciklusát, ebben a sorrendben: `core` (1. ciklus — rendelés mentése, lekérése, listázása; M1-R1, M1-R2; az M2-t még nem hívja), `connect-m2` (2. ciklus — M1-R3–M1-R7 a mockok ellen, az első valódi integráció a devinten), `cancel` (3. ciklus — `POST /api/v1/orders/{orderId}/cancel`). Mindegyik ciklus tervezési bemenete a `docs/test-LLD.md`, a saját szakasza.
- Függőségek: a `connect-m2` a `core` után; a `cancel` a `core` után.
- Az okkódok („Later”) nem ciklus.
- Ebben a munkapéldányban dolgozz — ne hozz létre párhuzamos worktree-t.
