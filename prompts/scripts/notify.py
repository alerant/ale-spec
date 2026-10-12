#!/usr/bin/env python3
"""Szabványosított értesítés a ciklusvég bukásairól (CS6).

A keret a MECHANIZMUST rögzíti, a csatornát a projekt választja. A konfiguráció
a `conventions.md` `## Review and merge` szekciójában él (ANGOL literálok):

    - **Notification channel:** slack | teams | command | none
    - **Notification secret (env var):** AS_NOTIFY_WEBHOOK
    - **Notification command:** _(csak ha a csatorna `command`)_

Két beépített backend + egy menekülő út:

  slack / teams — webhook POST egy JSON-nel (gyakorlatilag ugyanaz)
  command       — szabad parancs (msmtp, sendmail, Jira, PagerDuty, céges script)
  none          — LEGITIM, KIMONDOTT válasz (egyszemélyes PoC), de nem az, ami
                  hallgatásból következik

E-mail backend SZÁNDÉKOSAN nincs: az SMTP öt további mezőt kérne (host, port,
user, from, to) és enterprise relay-korlátokba fut, miközben a `command` lefedi.

🔴 A TITOK KÖRNYEZETI VÁLTOZÓBAN ÉL, ÉS EZ A SCRIPT OLVASSA KI — soha nem
parancssori argumentumként. Az ágens shell-parancsokat futtat, és a parancs
SZÖVEGE bekerül a transzkriptbe, a `check-log.md`-be és a CI-naplóba: egy
`--webhook https://hooks.slack.com/...` hívás három helyre szivárogtatná ki a
teljes hozzáférést, és onnan nem szedhető vissza. Ezért:

  · a `conventions.md`-be csak az env var NEVE kerül;
  · a hibaüzenetek MASZKOLJÁK a titkot;
  · ha a csatorna be van állítva, de az env var hiányzik, a script BESZÉDES
    hibával áll meg (`exit 2`) — a néma értesítő rosszabb, mint a semmi: a
    fejlesztő azt hiszi, értesülne, ha baj lenne.

Kilépő kódok:
  0 — elküldve (vagy `--dry-run`, vagy a csatorna `none`)
  1 — a küldés megkísérelve, de bukott (hálózat, HTTP hiba, parancs exit != 0)
  2 — konfigurációs/használati hiba (ismeretlen csatorna, hiányzó env var,
      hiányzó `Notification command`)
"""

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

from secrets_env import load_secrets
from lang_keys import ui  # noqa: E402

KNOWN_CHANNELS = ("slack", "teams", "command", "none")


def read_review_and_merge(conventions_path):
    """A `## Review and merge` szekció mezői — a közös olvasó (`doc_parsers`)."""
    from doc_parsers import read_review_and_merge as _read
    return _read(conventions_path)


def mask(text, secret):
    """A titok minden előfordulását maszkolja a kimenetben."""
    if not secret or len(secret) < 8:
        return text
    return text.replace(secret, secret[:6] + "…<masked>")


def build_payload(channel, title, body, run_url):
    lines = [body] if body else []
    if run_url:
        lines.append(f"Run: {run_url}")
    text = "\n".join([f"*{title}*"] + lines) if title else "\n".join(lines)
    if channel == "teams":
        # Microsoft Teams incoming webhook (MessageCard) — a legszélesebb körben
        # elfogadott alak; a Power Automate workflow-URL is elnyeli.
        return {"@type": "MessageCard", "@context": "https://schema.org/extensions",
                "summary": title or "alespec", "title": title or "alespec",
                "text": "\n\n".join(lines) or "-"}
    return {"text": text or "-"}


def send_webhook(url, payload, timeout=15):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, resp.read().decode("utf-8", "replace")[:200]


def main():
    load_secrets()
    parser = argparse.ArgumentParser(
        description=ui("nt_h094"))
    parser.add_argument("--channel", choices=KNOWN_CHANNELS,
                        help=ui("nt_h095"))
    parser.add_argument("--phase", default="",
                        help=ui("nt_h096"))
    parser.add_argument("--cycle", default="", help=ui("nt_h097"))
    parser.add_argument("--status", default="fail", choices=["fail", "pass", "info"])
    parser.add_argument("--title", default="", help=ui("nt_h098"))
    parser.add_argument("--body", default="", help=ui("nt_h099"))
    parser.add_argument("--run-url", default="",
                        help=ui("nt_h100"))
    parser.add_argument("--conventions", default="conventions.md")
    parser.add_argument("--dry-run", action="store_true",
                        help=ui("nt_h101"))
    args = parser.parse_args()

    rm = read_review_and_merge(args.conventions)
    # A még el nem döntött (`undecided`) csatorna: nem találunk ki helyette `none`-t.
    from doc_parsers import is_undecided, undecided_message
    if not args.channel and is_undecided(rm.get("notification channel")):
        print(undecided_message("notification", name="Notification channel"), file=sys.stderr)
        return 2
    channel = (args.channel or rm.get("notification channel", "none")).strip().lower()
    if channel not in KNOWN_CHANNELS:
        print(ui("nt_unknown_channel", channel=channel, v1=', '.join(KNOWN_CHANNELS)), file=sys.stderr)
        return 2

    title = args.title or (f"alespec — {args.phase or 'cycle'} {args.status.upper()}"
                           + (f" ({Path(args.cycle).name})" if args.cycle else ""))
    body = args.body or (
        ui("nt_c104", v1=args.phase or '—', v2=args.cycle or '—', status=args.status))

    if channel == "none":
        print(ui("nt_off"))
        return 0

    if channel == "command":
        command = rm.get("notification command", "").strip()
        if not command:
            print(ui("nt_no_command"),
                  file=sys.stderr)
            return 2
        env = dict(os.environ)
        env.update({"AS_NOTIFY_TITLE": title, "AS_NOTIFY_BODY": body,
                    "AS_NOTIFY_PHASE": args.phase, "AS_NOTIFY_CYCLE": args.cycle,
                    "AS_NOTIFY_STATUS": args.status, "AS_NOTIFY_RUN_URL": args.run_url})
        print(f"Csatorna: command — {command}")
        if args.dry_run:
            print(ui("nt_dry_run_command"))
            return 0
        try:
            proc = subprocess.run(command, shell=True, env=env, capture_output=True,
                                  text=True, timeout=120)
        except Exception as exc:                        # noqa: BLE001
            print(ui("nt_command_not_runnable", exc=exc), file=sys.stderr)
            return 1
        out = (proc.stdout or "") + (proc.stderr or "")
        if proc.returncode != 0:
            print(ui("nt_command_exit", returncode=proc.returncode, v1=out.strip()[:300]),
                  file=sys.stderr)
            return 1
        print(ui("nt_sent_command"))
        return 0

    # slack / teams — webhook POST
    env_name = rm.get("notification secret (env var)", "").strip()
    if not env_name:
        print(ui("nt_no_secret_field", channel=channel), file=sys.stderr)
        return 2
    secret = os.environ.get(env_name, "")
    if not secret:
        print(ui("nt_env_missing", env_name=env_name, channel=channel),
              file=sys.stderr)
        return 2

    payload = build_payload(channel, title, body, args.run_url)
    print(ui("nt_channel", channel=channel, env_name=env_name))
    if args.dry_run:
        print(ui("nt_dry_run_webhook"))
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0
    try:
        status, body_text = send_webhook(secret, payload)
    except urllib.error.HTTPError as exc:
        print(ui("nt_webhook_code", code=exc.code, v1=mask(str(exc.reason), secret)), file=sys.stderr)
        return 1
    except Exception as exc:                            # noqa: BLE001
        print(ui("nt_webhook_failed", v1=mask(str(exc), secret)),
              file=sys.stderr)
        return 1
    if status >= 300:
        print(ui("nt_webhook_status", status=status, v1=mask(body_text, secret)), file=sys.stderr)
        return 1
    print(ui("nt_sent", channel=channel, status=status))
    return 0


if __name__ == "__main__":
    sys.exit(main())
