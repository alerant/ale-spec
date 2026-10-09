#!/usr/bin/env python3
"""Helyi TLS-tanúsítványok a tesztekhez — minden mock és segédkomponens HTTPS-en futhat.

Egy futás egy friss, helyi CA-t (önaláírt, `CA:TRUE`) és egyetlen, általa aláírt
szerver-tanúsítványt + kulcsot készít, amelynek SAN-ja minden megadott hosztot lefed
(az IP-cím IP-SAN, a név DNS-SAN lesz). `--negative` mellett a hibás esetek
szerver-tanúsítványait is elkészíti ugyanazokra a hosztokra:

  expired        az érvényessége a múltban véget ért
  not-yet-valid  az érvényessége a jövőben kezdődik
  wrong-host     a SAN-ja csak `wrong.invalid`
  foreign-ca     egy második, külön CA írta alá (NEM a megbízható; a
                 `negative/foreign-ca.pem` ennek a tanúsítványa)

Hová kerülnek a fájlok:
  `<out>/<UTC időbélyeg, pl. 20261009T120000Z>/`
      ca.pem, ca.key, server.pem, server.key, tls.json (a futás leírása)
      negative/<eset>/server.pem, negative/<eset>/server.key
  Az `<out>` alapértéke a munkakönyvtár `.alespec-tls/` mappája. Ez gitignore-olt
  (a telepítő teszi a `.gitignore`-ba): a kulcsok SOHA nem kerülnek a repóba. Minden
  futás új almappát nyit, és törli a korábbi futás-mappákat (csak az időbélyeg-alakú
  mappákat; a `README.md` és minden más marad). A privát kulcsok módja 0600; a script
  kulcs-tartalmat soha nem ír ki.

A kliens oldal bizalma a projekt dolga — a script csak a CA-t adja. Példák:
  - Node.js: `NODE_EXTRA_CA_CERTS=<run>/ca.pem`
  - Python requests: `REQUESTS_CA_BUNDLE=<run>/ca.pem`
  - curl: `--cacert <run>/ca.pem`
  - Java: truststore `keytool -importcert -alias local-ca -file <run>/ca.pem
    -keystore <truststore> -storepass <jelszó> -noprompt`
  - a projekt saját beállítás-kulcsa a CA-fájl útjára, vagy egy truststore

Háttér: a Python `cryptography` csomag, ha importálható; különben az `openssl`
parancs. Az `openssl` háttér a lejárt / még nem érvényes esetet csak akkor tudja
elkészíteni, ha az `openssl x509` ismeri a `-not_before` / `-not_after` kapcsolót
(OpenSSL 3.4+); különben ezt a két esetet kihagyja, és az okát a kimenet jelzi.

Használat:
  local-tls.py --hosts localhost,127.0.0.1,mock-idp [--negative] [--days 2]
               [--out .alespec-tls] [--json]
  local-tls.py --reuse <futás-mappa> [--json]     # nem készít újat, csak ellenőriz

Kilépő kód: 0 = rendben; 2 = használati hiba (vagy `--reuse` mellett hiányzó fájl);
4 = hiányzó eszköz (sem a `cryptography` csomag, sem az `openssl` parancs).
"""
import argparse
import datetime as dt
import ipaddress
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_OUT = ".alespec-tls"
MANIFEST = "tls.json"
RUN_DIR_RE = re.compile(r"^\d{8}T\d{6}Z(-\d+)?$")
NEGATIVE_CASES = ("expired", "not-yet-valid", "wrong-host", "foreign-ca")
WRONG_HOST = "wrong.invalid"
CA_DAYS = 30

_MSG = {
    "hu": {
        "no_hosts": "HIBA: a --hosts kötelező (vesszővel elválasztott lista), kivéve --reuse mellett",
        "empty_hosts": "HIBA: a --hosts lista üres",
        "reuse_mix": "HIBA: a --reuse mellett nem adható meg --hosts, --negative vagy --days",
        "bad_days": "HIBA: a --days pozitív egész legyen",
        "reuse_missing": "HIBA: a futás-mappából hiányzik: {files}",
        "reuse_not_dir": "HIBA: a futás-mappa nem létezik: {path}",
        "no_backend": ("HIBA: nincs TLS-háttér — telepítsd a `cryptography` Python-csomagot "
                       "(`pip install cryptography`) vagy az `openssl` parancsot"),
        "no_crypto": "HIBA: a kért háttér nem érhető el: hiányzik a `cryptography` Python-csomag",
        "no_openssl": "HIBA: a kért háttér nem érhető el: hiányzik az `openssl` parancs",
        "openssl_fail": "HIBA: az `openssl` hívás sikertelen: {cmd}\n{err}",
        "skip_backdate": ("az `openssl` ({ver}) nem ismeri a `-not_before`/`-not_after` "
                          "kapcsolót (OpenSSL 3.4+ kell) — ez az eset kihagyva"),
        "run_dir": "futás-mappa:  {v}",
        "ca": "CA:           {v}",
        "cert": "tanúsítvány:  {v}",
        "key": "kulcs:        {v}",
        "hosts": "hosztok:      {v}",
        "backend": "háttér:       {v}",
        "neg": "hibás eset:   {case}: {cert}",
        "neg_skip": "kihagyva:     {case}: {reason}",
        "removed": "törölt régi futás: {v}",
    },
    "en": {
        "no_hosts": "ERROR: --hosts is required (comma-separated list), except with --reuse",
        "empty_hosts": "ERROR: the --hosts list is empty",
        "reuse_mix": "ERROR: --hosts, --negative or --days cannot be given with --reuse",
        "bad_days": "ERROR: --days must be a positive integer",
        "reuse_missing": "ERROR: missing from the run folder: {files}",
        "reuse_not_dir": "ERROR: the run folder does not exist: {path}",
        "no_backend": ("ERROR: no TLS backend — install the `cryptography` Python package "
                       "(`pip install cryptography`) or the `openssl` command"),
        "no_crypto": "ERROR: the requested backend is not available: the `cryptography` Python package is missing",
        "no_openssl": "ERROR: the requested backend is not available: the `openssl` command is missing",
        "openssl_fail": "ERROR: the `openssl` call failed: {cmd}\n{err}",
        "skip_backdate": ("`openssl` ({ver}) does not know the `-not_before`/`-not_after` "
                          "options (OpenSSL 3.4+ needed) — this case is skipped"),
        "run_dir": "run folder:   {v}",
        "ca": "CA:           {v}",
        "cert": "certificate:  {v}",
        "key": "key:          {v}",
        "hosts": "hosts:        {v}",
        "backend": "backend:      {v}",
        "neg": "negative:     {case}: {cert}",
        "neg_skip": "skipped:      {case}: {reason}",
        "removed": "removed old run: {v}",
    },
}


class ToolMissing(Exception):
    """Hiányzó háttér-eszköz (exit 4)."""


def _lang():
    try:
        from lang_keys import load_keys
        return load_keys().get("lang") or "hu"
    except (ImportError, SystemExit, Exception):  # a nyelv hiánya nem állíthatja meg
        return "hu"


_LANG = None  # a projekt nyelve, első használatkor töltődik


def msg(key, **kw):
    global _LANG
    if _LANG is None:
        _LANG = _lang()
    text = _MSG.get(_LANG, _MSG["hu"])[key]
    return text.format(**kw) if kw else text


def _now():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def _is_ip(host):
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def _write_key_file(path, data):
    """A privát kulcs 0600 módban — már a létrehozáskor, nem utólag."""
    path = Path(path)
    if path.exists():
        path.unlink()
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(data)
    os.chmod(path, 0o600)


# --- háttér: cryptography -----------------------------------------------------

class CryptoBackend:
    name = "cryptography"

    def __init__(self):
        try:
            from cryptography import x509
            from cryptography.hazmat.primitives import hashes, serialization
            from cryptography.hazmat.primitives.asymmetric import ec
            from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID
        except ImportError as e:
            raise ToolMissing(msg("no_crypto")) from e
        self.x509, self.hashes, self.ser, self.ec = x509, hashes, serialization, ec
        self.NameOID, self.EKU = NameOID, ExtendedKeyUsageOID

    def can_backdate(self):
        return True, None

    def _key(self):
        return self.ec.generate_private_key(self.ec.SECP256R1())

    def _save_key(self, key, path):
        _write_key_file(path, key.private_bytes(
            self.ser.Encoding.PEM, self.ser.PrivateFormat.PKCS8, self.ser.NoEncryption()))

    def _save_cert(self, cert, path):
        Path(path).write_bytes(cert.public_bytes(self.ser.Encoding.PEM))

    def make_ca(self, cn, cert_path, key_path, days):
        x509 = self.x509
        key = self._key()
        name = x509.Name([x509.NameAttribute(self.NameOID.COMMON_NAME, cn)])
        now = _now()
        cert = (x509.CertificateBuilder()
                .subject_name(name).issuer_name(name)
                .public_key(key.public_key())
                .serial_number(x509.random_serial_number())
                .not_valid_before(now - dt.timedelta(minutes=5))
                .not_valid_after(now + dt.timedelta(days=days))
                .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
                .add_extension(x509.KeyUsage(
                    digital_signature=True, content_commitment=False, key_encipherment=False,
                    data_encipherment=False, key_agreement=False, key_cert_sign=True,
                    crl_sign=True, encipher_only=False, decipher_only=False), critical=True)
                .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()),
                               critical=False)
                .sign(key, self.hashes.SHA256()))
        self._save_key(key, key_path)
        self._save_cert(cert, cert_path)
        return {"cert": cert, "key": key}

    def make_server(self, ca, hosts, cert_path, key_path, not_before, not_after):
        x509 = self.x509
        key = self._key()
        sans = [x509.IPAddress(ipaddress.ip_address(h)) if _is_ip(h) else x509.DNSName(h)
                for h in hosts]
        ca_cert, ca_key = ca["cert"], ca["key"]
        cert = (x509.CertificateBuilder()
                .subject_name(x509.Name([x509.NameAttribute(self.NameOID.COMMON_NAME, hosts[0])]))
                .issuer_name(ca_cert.subject)
                .public_key(key.public_key())
                .serial_number(x509.random_serial_number())
                .not_valid_before(not_before)
                .not_valid_after(not_after)
                .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
                .add_extension(x509.KeyUsage(
                    digital_signature=True, content_commitment=False, key_encipherment=False,
                    data_encipherment=False, key_agreement=True, key_cert_sign=False,
                    crl_sign=False, encipher_only=False, decipher_only=False), critical=True)
                .add_extension(x509.ExtendedKeyUsage([self.EKU.SERVER_AUTH]), critical=False)
                .add_extension(x509.SubjectAlternativeName(sans), critical=False)
                .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(
                    ca_key.public_key()), critical=False)
                .sign(ca_key, self.hashes.SHA256()))
        self._save_key(key, key_path)
        self._save_cert(cert, cert_path)


# --- háttér: openssl parancs --------------------------------------------------

_OPENSSL_CNF = """\
[ req ]
distinguished_name = dn
prompt = no
[ dn ]
CN = placeholder
[ v3_ca ]
basicConstraints = critical,CA:TRUE,pathlen:0
keyUsage = critical,keyCertSign,cRLSign,digitalSignature
subjectKeyIdentifier = hash
[ v3_srv ]
basicConstraints = critical,CA:FALSE
keyUsage = critical,digitalSignature,keyAgreement
extendedKeyUsage = serverAuth
subjectAltName = @alt
authorityKeyIdentifier = keyid
[ alt ]
"""


class OpensslBackend:
    name = "openssl"

    def __init__(self):
        self.exe = shutil.which("openssl")
        if not self.exe:
            raise ToolMissing(msg("no_openssl"))
        self.version = self._run(["version"]).strip()
        self._tmp = tempfile.TemporaryDirectory(prefix="local-tls-")

    def _run(self, args):
        cmd = [self.exe] + args
        p = subprocess.run(cmd, capture_output=True, text=True)
        if p.returncode != 0:
            raise RuntimeError(msg("openssl_fail", cmd=" ".join(args[:2]), err=p.stderr.strip()))
        return p.stdout

    def can_backdate(self):
        p = subprocess.run([self.exe, "x509", "-help"], capture_output=True, text=True)
        if "-not_before" in (p.stdout + p.stderr):
            return True, None
        return False, msg("skip_backdate", ver=self.version)

    def _cnf(self, hosts=()):
        lines = [_OPENSSL_CNF]
        d = i = 0
        for h in hosts:
            if _is_ip(h):
                i += 1
                lines.append(f"IP.{i} = {h}\n")
            else:
                d += 1
                lines.append(f"DNS.{d} = {h}\n")
        if not hosts:  # az üres [alt] szakasz hibát adna — a CA-hoz nem kell
            lines[0] = lines[0].replace("subjectAltName = @alt\n", "")
        path = Path(self._tmp.name) / f"cnf-{secrets.token_hex(4)}.cnf"
        path.write_text("".join(lines), encoding="utf-8")
        return str(path)

    def _genkey(self, key_path):
        pem = self._run(["genpkey", "-algorithm", "EC", "-pkeyopt", "ec_paramgen_curve:P-256"])
        _write_key_file(key_path, pem.encode())

    @staticmethod
    def _serial():
        return hex(secrets.randbits(120) | 1)

    def make_ca(self, cn, cert_path, key_path, days):
        self._genkey(key_path)
        cnf = self._cnf()
        self._run(["req", "-x509", "-new", "-config", cnf, "-key", str(key_path),
                   "-subj", f"/CN={cn}", "-days", str(days), "-sha256",
                   "-extensions", "v3_ca", "-set_serial", self._serial(), "-out", str(cert_path)])
        return {"cert": str(cert_path), "key": str(key_path)}

    def make_server(self, ca, hosts, cert_path, key_path, not_before, not_after):
        self._genkey(key_path)
        cnf = self._cnf(hosts)
        csr = Path(self._tmp.name) / f"csr-{secrets.token_hex(4)}.pem"
        self._run(["req", "-new", "-config", cnf, "-key", str(key_path),
                   "-subj", f"/CN={hosts[0]}", "-out", str(csr)])
        fmt = "%Y%m%d%H%M%SZ"
        args = ["x509", "-req", "-in", str(csr), "-CA", ca["cert"], "-CAkey", ca["key"],
                "-set_serial", self._serial(), "-sha256",
                "-extfile", cnf, "-extensions", "v3_srv", "-out", str(cert_path)]
        ok, _ = self.can_backdate()
        if ok:
            args += ["-not_before", not_before.strftime(fmt), "-not_after", not_after.strftime(fmt)]
        else:
            args += ["-days", str(max(1, (not_after - _now()).days))]
        self._run(args)


def pick_backend(forced=None):
    if forced == "cryptography":
        return CryptoBackend()
    if forced == "openssl":
        return OpensslBackend()
    try:
        return CryptoBackend()
    except ToolMissing:
        pass
    try:
        return OpensslBackend()
    except ToolMissing:
        raise ToolMissing(msg("no_backend"))


# --- futás-mappák -------------------------------------------------------------

def new_run_dir(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    stamp = _now().strftime("%Y%m%dT%H%M%SZ")
    run, n = out / stamp, 1
    while run.exists():
        n += 1
        run = out / f"{stamp}-{n}"
    run.mkdir()
    os.chmod(run, 0o700)
    return run


def prune_old_runs(out, keep):
    """A korábbi futás-mappák törlése — csak az időbélyeg-alakúak; minden más marad."""
    removed = []
    for p in Path(out).iterdir():
        if p.is_dir() and not p.is_symlink() and RUN_DIR_RE.match(p.name) and p.resolve() != keep.resolve():
            shutil.rmtree(p)
            removed.append(str(p))
    return removed


def generate(backend, hosts, out, days, negative):
    run = new_run_dir(out)
    removed = prune_old_runs(out, run)
    now = _now()
    ca_days = max(CA_DAYS, days + 1)
    ca = backend.make_ca("ale-spec local test CA", run / "ca.pem", run / "ca.key", ca_days)
    backend.make_server(ca, hosts, run / "server.pem", run / "server.key",
                        now - dt.timedelta(minutes=5), now + dt.timedelta(days=days))
    result = {
        "run_dir": str(run.resolve()),
        "ca": str((run / "ca.pem").resolve()),
        "server_cert": str((run / "server.pem").resolve()),
        "server_key": str((run / "server.key").resolve()),
        "hosts": hosts,
        "negative": {},
        "skipped": {},
        "backend": backend.name,
    }
    if negative:
        neg = run / "negative"
        neg.mkdir()
        can_backdate, reason = backend.can_backdate()
        windows = {
            "expired": (now - dt.timedelta(days=10), now - dt.timedelta(days=1)),
            "not-yet-valid": (now + dt.timedelta(days=1), now + dt.timedelta(days=10)),
        }
        foreign = None
        for case in NEGATIVE_CASES:
            if case in windows and not can_backdate:
                result["skipped"][case] = reason
                continue
            d = neg / case
            d.mkdir()
            nb, na = windows.get(case, (now - dt.timedelta(minutes=5), now + dt.timedelta(days=days)))
            signer, case_hosts = ca, hosts
            if case == "wrong-host":
                case_hosts = [WRONG_HOST]
            if case == "foreign-ca":
                foreign = backend.make_ca("ale-spec foreign (untrusted) CA", neg / "foreign-ca.pem",
                                          neg / "foreign-ca.key", ca_days)
                signer = foreign
            backend.make_server(signer, case_hosts, d / "server.pem", d / "server.key", nb, na)
            result["negative"][case] = {"cert": str((d / "server.pem").resolve()),
                                        "key": str((d / "server.key").resolve())}
            if case == "foreign-ca":
                result["negative"][case]["ca"] = str((neg / "foreign-ca.pem").resolve())
    (run / MANIFEST).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                                encoding="utf-8")
    return result, removed


def reuse(run):
    run = Path(run)
    if not run.is_dir():
        print(msg("reuse_not_dir", path=run), file=sys.stderr)
        return None
    missing = [f for f in ("ca.pem", "server.pem", "server.key") if not (run / f).is_file()]
    if missing:
        print(msg("reuse_missing", files=", ".join(missing)), file=sys.stderr)
        return None
    try:
        manifest = json.loads((run / MANIFEST).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        manifest = {}
    result = {
        "run_dir": str(run.resolve()),
        "ca": str((run / "ca.pem").resolve()),
        "server_cert": str((run / "server.pem").resolve()),
        "server_key": str((run / "server.key").resolve()),
        "hosts": manifest.get("hosts", []),
        "negative": {},
        "skipped": manifest.get("skipped", {}),
        "backend": manifest.get("backend"),
    }
    neg = run / "negative"
    for case in NEGATIVE_CASES:
        c, k = neg / case / "server.pem", neg / case / "server.key"
        if c.is_file() and k.is_file():
            result["negative"][case] = {"cert": str(c.resolve()), "key": str(k.resolve())}
            if case == "foreign-ca" and (neg / "foreign-ca.pem").is_file():
                result["negative"][case]["ca"] = str((neg / "foreign-ca.pem").resolve())
    return result


def print_human(result, removed=()):
    print(msg("run_dir", v=result["run_dir"]))
    print(msg("ca", v=result["ca"]))
    print(msg("cert", v=result["server_cert"]))
    print(msg("key", v=result["server_key"]))
    print(msg("hosts", v=", ".join(result["hosts"])))
    print(msg("backend", v=result["backend"]))
    for case, files in result["negative"].items():
        print(msg("neg", case=case, cert=files["cert"]))
    for case, reason in result.get("skipped", {}).items():
        print(msg("neg_skip", case=case, reason=reason))
    for r in removed:
        print(msg("removed", v=r))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--hosts", help="vesszővel elválasztott hosztok (IP → IP-SAN, név → DNS-SAN)")
    ap.add_argument("--out", default=DEFAULT_OUT, help=f"az alap-mappa (alapérték: {DEFAULT_OUT})")
    ap.add_argument("--reuse", metavar="FUTÁS", help="meglévő futás-mappa ellenőrzése, új nélkül")
    ap.add_argument("--negative", action="store_true", help="a hibás esetek tanúsítványai is")
    ap.add_argument("--days", type=int, default=None, help="a jó tanúsítvány érvényessége (nap, alapérték: 2)")
    ap.add_argument("--json", action="store_true", help="gépi kimenet")
    ap.add_argument("--backend", choices=("cryptography", "openssl"), help=argparse.SUPPRESS)  # próbához
    args = ap.parse_args()

    if args.reuse:
        if args.hosts or args.negative or args.days is not None:
            print(msg("reuse_mix"), file=sys.stderr)
            return 2
        result = reuse(args.reuse)
        if result is None:
            return 2
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print_human(result)
        return 0

    if not args.hosts:
        print(msg("no_hosts"), file=sys.stderr)
        return 2
    hosts = list(dict.fromkeys(h.strip() for h in args.hosts.split(",") if h.strip()))
    if not hosts:
        print(msg("empty_hosts"), file=sys.stderr)
        return 2
    days = 2 if args.days is None else args.days
    if days < 1:
        print(msg("bad_days"), file=sys.stderr)
        return 2

    try:
        backend = pick_backend(args.backend)
    except ToolMissing as e:
        print(str(e), file=sys.stderr)
        return 4
    try:
        result, removed = generate(backend, hosts, args.out, days, args.negative)
    except RuntimeError as e:
        print(str(e), file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_human(result, removed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
