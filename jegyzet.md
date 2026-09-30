- a locak CICD-ben is kell deploy fázis, be kell építeni a merge-and-deploy fázisba, ott is simán lehet termék. és abban abban ugyan úgy lehet dev-es teszt kör még ide beépítve, vagy akár master merge check és sonar is. 



### A kétirányú lefedettség különbsége                                                                                                                                                                                                                
                                                                                                                                                                                                                                                        
   Irány                                                      │ Kérdés                                                    │ Célja
  ────────────────────────────────────────────────────────────┼───────────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
   Normál lefedettség(Spec → Terv)                            │ „Megterveztünk-e mindent, amit a specifikáció kért?”      │ Biztosítja, hogy semmi ne maradjon ki, amit a feladat és a DoD (Definition of Done) előírt.
   Fordított lefedettség(Terv → Spec)                         │ „Van-e olyan dolog a tervben, amit senki sem kért?”       │ Biztosítja, hogy a fejlesztő ne fejlesszen önkényesen felesleges dolgokat (nincs „aranyozás”, nincs hívatlan refaktorálás).