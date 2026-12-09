#!/usr/bin/env python3
"""<name> — <one sentence>.

A factory ale-spec plugin (contract 1). Input: `input.json` (path in AS_INPUT); answer:
`<out_dir>/result.json`, written by `alespec_plugin`. Only the standard library and
`alespec_plugin` may be imported. Everything this plugin writes is English.
"""
import alespec_plugin as ap


def check(ctx, s):
    # look at the settings and the environment; never write the config
    if not s.get("token_env"):
        ctx.finish(ap.FAIL_FATAL, "setting `token_env` is empty",
                   instructions=f"Set it with ./alespec plugin update {ctx.instance}.")
    if not ctx.has_secret(s["token_env"]):
        ctx.finish(ap.FAIL_FATAL, f"secret {s['token_env']} is not set",
                   instructions=f"Put {s['token_env']}=<value> into a file in .alespec-secrets/.")
    ctx.finish(ap.PASS, "settings and environment are fine")


def run(ctx, s):
    findings = []  # [(stable id, text)] — the same problem gets the same id in every round
    report = ctx.out("report.md")
    report.write_text("# <name> report\n", encoding="utf-8")
    if findings:
        ctx.finish(ap.FAIL_FIXABLE, f"{len(findings)} findings",
                   items=[{"id": i, "text": t} for i, t in findings], reports=["report.md"])
    ctx.finish(ap.PASS, "0 findings", reports=["report.md"])


def main():
    ctx = ap.context()
    s = ctx.settings()
    if s.get("skip_in_ci") and ap.in_ci():
        ctx.finish(ap.SKIPPED, "skip_in_ci is set and this is a CI run")
    if s.get("only_in_ci") and not ap.in_ci():
        ctx.finish(ap.SKIPPED, "only_in_ci is set and this is not a CI run")
    if ctx.action == "check":
        check(ctx, s)
    if ctx.action == "teardown":
        ctx.finish(ap.PASS, "nothing to clean up")
    run(ctx, s)


if __name__ == "__main__":
    main()
