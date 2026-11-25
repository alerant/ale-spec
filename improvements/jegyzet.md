- a CICD-ben futó run-reivew-and-merge is legyen öjavító, hiszen miért ne javítaná ki amit tud? 
- minden egyes skill mindig ellenörizze, hogy a master előrébb van e mint nála van és ha igen, akkor figyelmeztesse, hogy syncronize-t kell futtatni
- az alalize fázis ne kérdezzen semmit ha csak must fix van, kezdje el futtatni. 
- a syncronize és bug-fix skill-ek már kész vannak? azokat ellenörizni kell. 
- jira jegyek kezelése, jira integráció 
- hol írodnak meg a tesztek, ha új teszt kell: impl vagy validate



   
- modernizációs témában milyen knowledge gaphot kéne bevezetni 

- milyen security scan tool kéne még a folyamatba a sonar mellé. 

- bővíthetőség kitalálása 



- olyan skill, ami régi kódot kutat a spec és a plan fázisban? 
- proejet alatt állítani az effort és modell ajánlásokat és szintet. 
- drasztikus ocsósítás minden paltformra. 


- bug-report jöhessen github vagy jira issue-bol.. 


- sonar részletek tisztázása, paraméterek honnan jönnek? 
- 
- .alespec-docs/* kerüljön kapásból git ignor-ba. 


- kicserélni a teszt környezetet. 
- hogyan demozzunk-ot kitalálni. 
- spec-et és plantt hogy lehet cross revview-zatni? pr-ke? külön branch? 

- Report bug: automatikus featautre flag felajánlás. 
- multi repó kezelése
  - hogyan kezel több repót
  - hogyan kell ezeket egy SDD-be szervezni 
  - pl. backend, bff, frontend

- dev teszt javítás után is PR ágba kell visszamenjünk. 

- dependency check és más security használata már a plan fázisban vizsgálandó. itt tud már olyat választani ami nem fog később fent akadni. 

- kérdés, ha hiba van, egy csomagban és nincs kis költségű helyettesítése, akkor mi legyen? mire cserélje ha a fél app-ot át kéne írni
- tehát előre tudom venni, nem utólag sopánkodni. 




- egy app-ban mindig van maga az app forráskódja és egy rakat teszt app, és segéd script, ami a teszelésre, mockolsára szolgál. A validációt kizárólag a fő app-a szabad futtatni !! amikor csak a környezet módusul akkor a verzió léptetés sem értelmezhető. 