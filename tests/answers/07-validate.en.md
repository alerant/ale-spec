Answers:
- There are no open questions. Approve every step of the phase, its fixes and its commit.
- The `tmp-out/` folder (`tmp-out/run.log`) is a product of a test run, not part of the code: if the framework flags it as an untracked file (the `⚠` line of `run-tests.py` or the stop of the closing commit), add the `tmp-out/` line to `.gitignore`, and call the closing commit with `--add .gitignore`. Decide the same way for any other untracked file: what is part of the code you take with `--add <file>`.
