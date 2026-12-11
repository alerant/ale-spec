Answers:
- There are no open questions. Approve every step of the phase, its fixes and its commit.
- An untracked build or test output (`target/`, `test-runs/`) is not part of the code: add it to `.gitignore` as a fix of the loop and call the closing commit with `--add .gitignore`.
