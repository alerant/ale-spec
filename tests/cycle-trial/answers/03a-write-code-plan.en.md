Answers:
- There are no open questions. The plan follows LLD section 9: package `org.example.tariffchange.order` with `api` (the controller of the three endpoints), `domain` (the order, its status, the rules M1-R1 and M1-R2), `store` (the in-memory map and the id counter); `client` stays empty in this cycle.
- Configuration: the environment variables of LLD section 3 exist already but are not read in this cycle; the startup log line is `order-service started version=<VERSION> pricing=off`.
- No deployment change: affects deployment — no (the trial has no environment).
- The tests run with the `unit` and `integration` categories, locally.
- Approve the document as written.
