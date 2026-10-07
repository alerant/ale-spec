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
   
- /home/adam/repositories/OTP/sajat/flowx-token-exchange-java/tmp/analizis1.md
/home/adam/repositories/OTP/sajat/flowx-token-exchange-java/tmp/analizis2.md
