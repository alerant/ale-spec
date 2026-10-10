<!-- Source note: the shape of file writes and compound shell commands. Some runners (for
     example an agent running in CI with an allow-list) do not permit shell redirection
     under any rule, and silently skip the denied step. The block is platform-neutral — no
     tool name may go into it, because the same text is installed on every platform. The
     conditional form is needed because a read-only agent is among the includers. Edit it
     in one place. -->
**File writes and shell commands.** If you write a file (a report, a log, an output), write it with the file-writing tool, not with shell redirection (`>`, `>>`, `tee`, heredoc): some runners' allow-lists do not permit it, and the step is silently skipped. Redirecting to `/dev/null` and `2>&1` are fine. Write a compound command (`&&`, `||`, `|`) only if every part is a simple command — a reading command, `cd`, a framework script or the project's test command —, because the allow-list matches each part separately; avoid command substitution (`$(…)`) and subshells (`( … )`).
