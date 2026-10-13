- a CICD-ben futó run-reivew-and-merge is legyen öjavító, hiszen miért ne javítaná ki amit tud? 
- minden egyes skill mindig ellenörizze, hogy a master előrébb van e mint nála van és ha igen, akkor figyelmeztesse, hogy syncronize-t kell futtatni
- az alalize fázis ne kérdezzen semmit ha csak must fix van, kezdje el futtatni. 
- a syncronize és bug-fix skill-ek már kész vannak? azokat ellenörizni kell. 
- jira jegyek kezelése, jira integráció 
- hol írodnak meg a tesztek, ha új teszt kell: impl vagy validate




- párhuzamos ciklusok: git branch tree setén  cikluson kívül írni kell a roadmap-et, ott ütközés lehet merge esetén !
- mi legyen a bugix branch neve
- CICD-ben nem jók a példa parancsok. elavulatk 
--------------------



- az analizis vegye észre, hogy másodszor fut, és a plan és a spec is, ha oda vissz kell térni.
   
- modernizációs témában milyen knowledge gaphot kéne bevezetni 

- milyen security scan tool kéne még a folyamatba a sonar mellé. 

- bővíthetőség kitalálása 


- ne legyenek egybeírt blokkok. olvashatatlan, mindig felsorolás legyen belőle. 
- mikor a sped, plan1 és plan2 visszaküld egy korábbi lépésbe, honnan fogja tudnia korábbi lépés hogy mit kell csinálni: ehhez kell egy új artifact vagy egy új rész a spec-ben és plan-ben: pl: to-be-corrected. 
- a plan-be kiderül a sepc hiányosság. Hogy térjünk vissza  spec íráshoz? 
  - ki futtassa? 
  - honnan tudja a spec író mivel kell bővíteni? (a)
  - review agent-nek valahogy extension-el tudné kéne adni ügyfél sepcikus szabályokat. 

- olyan skill, ami régi kódot kutat a spec és a plan fázisban? 
- proejet alatt állítani az effort és modell ajánlásokat és szintet. 
- drasztikus ocsósítás minden paltformra. 