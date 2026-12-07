<!-- Forrás-megjegyzés: CSAK gyakorló telepítésbe kerül (az `INCLUDE-TRAINING:shared/training-reviewer.md` jelölő
     az `as-reviewer`-ben; éles telepítésben a jelölés nyomtalanul eltűnik). -->
## Gyakorló telepítés — rövid review (erősebb a lenti szabályoknál)

Ez a keret gyakorló módban van telepítve (`--training-mode`): a review azt mutatja meg, hogy van kódreview, percek alatt.

- **Amit átnézel:** a diff-fájl termékkódját és a tesztjeit. A dokumentációt (`*.md`, `docs/`), a build-burkolókat (`mvnw`, `gradlew`) és a generált fájlokat kihagyod.
- **Összesen legfeljebb öt tétel.** `<status:must_fix>` csak valódi hiba: a kód megsért egy `DoD-NN` viselkedést, biztonsági hiba (titok-érték, sima HTTP a csak-HTTPS szabály ellenére, ártalmas parancs), vagy egy teszt semmit nem bizonyít. Minden más `<status:suggested>` vagy `<status:nice_to_have>`, egy-egy sorban.
- **Amit olvasol:** a diff-fájlt és a `spec.md` Definition of done-ját. Forrásfájlt csak egy Must fix megerősítéséhez nyitsz meg.
- **A szöveg:** az összegzés két mondat, a „nem néztem át mélyen” lista egy sor.
- **Gyors körben:** csak az, hogy az előző kör nyitott Must fix tételei lezárultak-e, és a javítás diffje.
