# zap — setup interview

You configure one instance of the `zap` factory plugin (`.alespec-plugins/<instance>/config.json`, the
`plugin_settings` key). The instance runs an OWASP ZAP **baseline** scan — passive: spidering and
passive rules, no attack — in a container (podman, else docker) against a **running** instance. Its
default anchor is `after_deploy` (priority 10): after the deployment of the merge-deploy-test phase,
before the dev test, once per deployment. A FAIL-level alert is an item, and at `after_deploy` it
stops the phase (a human decides). Explain each question in one or two sentences, give a
recommendation, and accept the developer's answer. Leave the framework fields (`run`, `teardown`,
`enabled`, `timeout`) to `/as-project-setup`.

## Questions

1. **Target** (`target_url`) — required: the address of the running instance. Recommend the dev
   address of the project (the deploy section of `conventions.md`: the health check or the dev URL).
   Without it the `check` is `FAIL_FATAL`.
2. **What counts as FAIL** (`fail_risk`, `rules_file`) — by default an alert of `high` risk is
   FAIL-level. A ZAP baseline rules file in the project (`rules_file`, `<rule id> TAB <IGNORE|WARN|FAIL>`
   lines — `zap-baseline.py -g` generates one) makes chosen rules FAIL (or IGNORE, for a reason).
   `fail_risk: none` = only the rules file decides.
3. **Network** (`network`) — `host` by default, so a target on `localhost` is reachable from the
   container; empty for the runtime's default network (a remote target).
4. **Spider time** (`spider_minutes`) — 1 minute by default; more for a large application.
5. **Container runtime and image** (`runtime`, `image`) — `auto` and `ghcr.io/zaproxy/zaproxy:stable`
   by default.
6. **Local tool instead of a container** (`command`) — optional: a shell command that writes the ZAP
   JSON report to the path in `AS_ZAP_REPORT` (the target is in `AS_ZAP_TARGET`).

No secret is needed.

## Check

At the end run:

    python3 <platform-scripts-folder>/plugin-run.py --check <instance>

`PASS` means `target_url` is set and a container runtime is found (or a custom command is set). On
`FAIL_FATAL`, show the message and the instructions.
