#!/usr/bin/env python3
import functools
import http.server
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import threading
import urllib.request


WEBSITE = Path(__file__).resolve().parent
DIST = WEBSITE / "target" / "dist"
BLOOD = os.environ.get(
    "BLOOD_BIN",
    r"C:\Users\Chris\AppData\Local\Temp\blood-web-win\toolchain\blood-0.0.30\bin\blood.exe",
)
DB = str(WEBSITE / "target" / "test-store")


def run(command):
    print("$", " ".join(str(part) for part in command), flush=True)
    try:
        result = subprocess.run(
            [str(part) for part in command],
            cwd=WEBSITE,
            capture_output=True,
            text=True,
            errors="replace",
        )
    except OSError as error:
        print(f"exit=127 {error}", flush=True)
        return 127
    if result.stdout:
        print(result.stdout, end="", flush=True)
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr, flush=True)
    print(f"exit={result.returncode}", flush=True)
    return result.returncode


def blood_command(*args):
    return [BLOOD, "--db", DB, *args]


def check_hosting(failures):
    nginx = (WEBSITE / "nginx.conf").read_text(encoding="utf-8")
    compose = (WEBSITE / "compose.yaml").read_text(encoding="utf-8")
    compose_wasm = (WEBSITE / "compose.wasm.yaml").read_text(encoding="utf-8")
    public_en = (WEBSITE / "public" / "index.html").read_text(encoding="utf-8")
    public_de = (WEBSITE / "public" / "de" / "index.html").read_text(encoding="utf-8")
    checks = {
        "nginx has no old host": "cloudfiebig" not in nginx,
        "nginx wasm mime": "application/wasm" in nginx,
        "nginx wasm csp": all(
            token in nginx
            for token in (
                "'wasm-unsafe-eval'",
                "connect-src 'self'",
                "'unsafe-inline'",
            )
        ),
        "compose mounts public": "./public:/usr/share/nginx/html:ro" in compose,
        "compose names bloodnotes.app": "bloodnotes.app" in compose,
        "compose wasm mounts dist": "./target/dist:/usr/share/nginx/html:ro" in compose_wasm
        and "cloudfiebig" not in compose_wasm,
        "public en uses bloodnotes.app": "https://bloodnotes.app/" in public_en
        and "cloudfiebig" not in public_en
        and "Find and replace inside a note is part of this work" in public_en,
        "public de uses bloodnotes.app": "https://bloodnotes.app/de/" in public_de
        and "cloudfiebig" not in public_de
        and "Suchen und Ersetzen in der Notiz gehört zu dieser Arbeit" in public_de,
    }
    for label, valid in checks.items():
        print(f"Hosting {label}: {'ok' if valid else 'FAILED'}", flush=True)
        failures += not valid
    return failures


def check_html(failures):
    for relative in ("index.html", "de/index.html"):
        path = DIST / relative
        try:
            html = path.read_text(encoding="utf-8")
            valid = (
                'data-bw-island="blood_notes_website.island"' in html
                and "/blood.js" not in html
                and "/demo.js" not in html
            )
        except OSError as error:
            print(f"HTML {relative}: {error}", flush=True)
            valid = False
        print(f"HTML {relative}: {'ok' if valid else 'FAILED'}", flush=True)
        failures += not valid
    return failures


def hosting_headers():
    nginx = (WEBSITE / "nginx.conf").read_text(encoding="utf-8")
    csp_match = re.search(r'Content-Security-Policy "([^"]+)"', nginx)
    mime_match = re.search(r"default_type\s+(application/wasm)\s*;", nginx)
    if not csp_match or not mime_match:
        raise ValueError("nginx.conf is missing Wasm CSP or MIME")
    return csp_match.group(1), mime_match.group(1)


def check_http(failures):
    if not DIST.is_dir():
        print("HTTP: target/dist is missing", flush=True)
        return failures + 1
    try:
        manifest = json.loads((DIST / "build-manifest.json").read_text(encoding="utf-8"))
        wasm = manifest["assets"]["island.wasm"]
        css = manifest["assets"]["styles.css"]
        csp, wasm_mime = hosting_headers()
    except (OSError, KeyError, ValueError) as error:
        print(f"HTTP manifest: {error}", flush=True)
        return failures + 1

    class DistHandler(http.server.SimpleHTTPRequestHandler):
        extensions_map = {
            **http.server.SimpleHTTPRequestHandler.extensions_map,
            ".wasm": wasm_mime,
        }

        def end_headers(self):
            self.send_header("Content-Security-Policy", csp)
            super().end_headers()

    handler = functools.partial(DistHandler, directory=str(DIST))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base = f"http://127.0.0.1:{server.server_port}"
        for path in ("/", "/de/", wasm, css, "/fonts/kinky-regular.woff2"):
            try:
                with urllib.request.urlopen(base + path, timeout=5) as response:
                    body = response.read()
                    valid = response.status == 200 and bool(body)
                    if path == "/":
                        valid = valid and response.headers.get("Content-Security-Policy") == csp
                    if path == wasm:
                        valid = valid and response.headers.get_content_type() == wasm_mime
            except Exception as error:
                print(f"HTTP {path}: {error}", flush=True)
                valid = False
            print(f"HTTP {path}: {'ok' if valid else 'FAILED'}", flush=True)
            failures += not valid
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
    return failures


def main(argv):
    if "--guard" in argv:
        return run(blood_command("check", "--all-errors"))

    failures = 0
    commands = (
        blood_command("check", "--all-errors"),
        blood_command("test", "--engine", "native"),
        blood_command(
            "build", "--release", "blood_notes_website.island.bw_call",
            "--target", "wasm32-unknown-unknown", "--emit", "cdylib",
            "-o", str(WEBSITE / "target" / "island.wasm"),
        ),
        blood_command(
            "build", "--release", "blood_notes_website.site.main",
            "-o", str(WEBSITE / "target" / "site-build.exe"),
        ),
        [str(WEBSITE / "target" / "site-build.exe")],
    )
    for command in commands:
        failures += run(command) != 0
    failures = check_hosting(failures)
    failures = check_html(failures)
    failures = check_http(failures)
    print(f"failures={failures}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
