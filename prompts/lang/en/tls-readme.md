> A generated file — the installer overwrites it on every run; put your own notes into another file.

# `.alespec-tls/` — local certificates for the tests

This folder holds the certificates of the **local** tests: a local CA generated per run and the server certificates that belong to it, so that the developed application, the mocks and the helper components run on HTTPS locally too. Its contents **never go into the repo**: `.gitignore` excludes them with the `.alespec-tls/*` rule, except for `README.md`.

## What goes here

- `<run>/ca.pem`, `ca.key` — the local CA of the run (the clients have to trust this one);
- `<run>/server.pem`, `server.key` — the server certificate for the given host names (SAN);
- `<run>/negative/<case>/` — the negative cases (`expired`, `not-yet-valid`, `wrong-host`, `foreign-ca`), for which the connection **has to refuse** to connect.

Produced by: `local-tls.py --hosts <host names> [--negative] [--json]` (among the framework's scripts). Every run gets a new CA, the next run cleans up the old ones.

## What must not go here

A real (not locally generated) certificate or key — those belong to the deployment sources of the project (a Secret, a key store). `secrets-check.py` stops a private key tracked in the repo.
