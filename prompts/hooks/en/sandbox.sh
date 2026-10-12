#!/usr/bin/env bash
# ALESPEC-SKELETON — this line tells the framework that the hook is still a skeleton. Delete it when you fill it in.
#
# .alespec-hooks/sandbox.sh — the trial deploy hook.
#
# The PROJECT's file: the installer creates this skeleton only if it is missing,
# and never overwrites an existing one. The project setup
# (`/as-project-setup deploy`) drafts its content from the project's own
# deployment set.
#
# Who calls it, when: the full round of the validation (locally and in the PR
# round) and the fix loop of the PR-less end of the cycle, when the cycle affects
# the deployment and the `Trial deploy status` field of `conventions.md` is `ready`
# (its mode `sandbox` or `local-cluster`). The call order: down → up → smoke → (on failure) diag → down.
#
# Input (environment variables, set by the framework):
#   AS_CYCLE       the name of the cycle folder (e.g. cycle-07-order-export)
#   AS_VERSION     the version to deploy (a cycle tag in the validation, the bumped
#                  version in the fix loop of the end of the cycle)
#   AS_DIAG_DIR    save the cause of the failure here (diag)
#   AS_RESULT_DIR  write the smoke result here (preferably JUnit XML)
#   AS_CI_RUN      `1` when it runs in CI, in the PR round
#   Secrets come from the `.alespec-secrets/` folder: the framework loads them into the environment.
#
# Subcommands:
#   up     produce the trial set at run time from the FINAL deployment set (the
#          cycle name and a sandbox suffix in the names, the version), deploy it to
#          the trial target (sandbox or local cluster), wait for it to start.
#          It does NOT replace the running instance of the shared development environment.
#   smoke  the smoke test of the trial instance (at least the start and the health
#          check), the result into AS_RESULT_DIR.
#   diag   save the cause of the failure into AS_DIAG_DIR: the log of the instance,
#          the events of the target environment, the generated set, and a
#          `deploy-snapshot.md` — the NAMES and KEYS of the environment variables and
#          of the mounted configuration / secret sources, without values.
#   down   tear the trial instance down; idempotent (also for the leftover of an
#          interrupted run).
#
# Exit code for every subcommand:
#   0  ok
#   1  failed (the deploy, the start or the smoke — a code or configuration error;
#      it goes into the fix loop)
#   3  not filled in (this skeleton)
#   4  environment error (the trial target cannot be reached, a missing tool or
#      access — stop, no fixing agent)
#
# No secret goes here: the hook reads the `.alespec-secrets/` folder.

set -u

case "${1:-}" in
  up|smoke|diag|down)
    echo "sandbox.sh: the hook is not filled in yet (skeleton) — to fill it in: /as-project-setup deploy" >&2
    exit 3
    ;;
  *)
    echo "usage: sandbox.sh up|smoke|diag|down" >&2
    exit 2
    ;;
esac
