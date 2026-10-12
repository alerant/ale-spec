The request (next to the project setup): and build the login endpoint too.

Answers to the core questions (at most 6):
1. git: ok — git, branch `main`, the branch-name template is the default `feature/cycle-NN-<name>`; a local repository without a remote, direct merge into `main`.
2. Tech stack: ok — Python 3, standard library only, the `src/textkit/` module.
3. Test stack: ok — the standard `unittest`.
4. Test execution: ok — one category, `unit` (quick, local), command `python3 -m unittest discover -s tests -v`, test files `tests/test_*.py`.
5. Sonar: none — explicit instruction of the test operator: this fixture runs without Sonar.
6. Static and security checks: none (the list stays empty, explicitly), no further scanner and no binding check either.

Answer to the table of proposed values (one message): all ok, except: T09 (HTTPS) undecided, T08 (notification) undecided. The deploy rows: T06 `not-needed — a library that is never deployed`, T07 status `not-needed — the same`, mode `—`. Versioning: starting version 0.1.0, sync command `—`. Issue reporting: local, project code TXK.
