> A generated file — the installer overwrites it on every run; put your own notes into another file.

# `.alespec-issues/` — analyses of the framework getting stuck

This folder belongs to the **project**, and it is **tracked**: the developer writes an analysis here with the `/as-report-alespec-issue` command when the ale-spec framework got stuck in the project (it stopped, its fix loop ran out, a manual workaround was needed) or behaved wrongly. One file is one analysis: `NN-<short-name>.md`, the sequence number is continuous within the folder, and it is **never reused** (the `.sequence` counter keeps it).

## Who it is for

The developers of the framework: the analysis describes the getting stuck with facts and sources, the technical cause, why the framework did not solve it by itself, and what should change at which point of the framework. The project setup (`conventions.md`, "Ale-spec issue reporting") says where it is forwarded: by default as an issue in the framework's repository, with the project code; before sending the command shows the content and asks for approval.

## What must not go here

A secret, a token, a password, the contents of `.alespec-secrets/`. Before sending, `alespec-issue.py scan` searches mechanically for internal host names, IP addresses, e-mail addresses and token-like lines.
