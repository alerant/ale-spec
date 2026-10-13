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

- hol fut a sonar: impl vagy validat vagy mindettő? 
- az init projektct nem töltötte ki a sonar részt a convesion.md-ben. 
- local CICD esetén, ha kell deploymentet is gyártani, az lehet egy külön cikus feladat, de később már az image cserélje és nexus push-ja már a merge-test fázis feladata. 
    - első körben, mikor a telepítést a cikus már elvégezte, nem kell telepíteni a as-merge-deploy-test fázisban, ezt valahonnan tudjan kéne. Viszont at eszeket meg le kéne futtatni, amik már dev tesztek még az első körben is. 
- auto commitok minden fázis után. 
- az analizis vegye észre, hogy másodszor fut, és a plan és a spec is, ha oda vissz kell térni.
   
- minden olyan esetben, mikor megakad, vagy hülyeséget csináln, készítsen egy analaízist az esetröl , kérdés, hogy hova és hogy juttassa el 
- modernizációs témában milyen knowledge gaphot kéne bevezetni 
- dev test esetben: ha bármilyen dev-es komponenst is érint egy változtatás (config map, stb...) akkor még a ciklus alatt ki kell telepíteni dev-re a teszthez, mert akkor a ciklus rész kell legyen a változtatás 
- milyen security scan tool kéne még a folyamatba a sonar mellé. 
- mindig https el kell minden mock-ot készíteni, mert a cert kezelés minden enterpire rendszerben jelen van. 


- mikor azt mondja, hogy a convension.md-t nem módosíthatja, akkor ajánlja fel, hogy a as-project-setup-al ugyan ebben a sessin-ben emg tudod csináni, adjon rá példa promtot. 

- drift csak impl után van? 
- a fix bug skill-ben le kell zárni a github-os issu-et. 
- hiányzik az asdev-brainst
- bővíthetőség kitalálása 
- issue report-ban nem kerülhet ügyfél adat, ezt külön figyelni kell. Legyen egy nézd át az issue-t hogy megfelelő e a szöveg, nincs e benne ügyfél adat, ha jóváhagyod feladom
- a plan-be kiderül a sepc hiányosság. Hogy térjünk vissza  spec íráshoz? 
  - ki futtassa? 
  - honnan tudja a spec író mivel kell bővíteni? (a)
  - review agent-nek valahogy extension-el tudné kéne adni ügyfél sepcikus szabályokat. 

- olyan skill, ami régi kódot kutat a spec és a plan fázisban? 
- 