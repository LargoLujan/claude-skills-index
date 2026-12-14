"""Cliente de GitHub de SOLO LECTURA.

Hace únicamente peticiones GET a https://api.github.com. No existe forma de crear, modificar ni borrar nada
con este fichero, aunque el token que se use tenga permisos de escritura. Es lo único que se le permite
ejecutar a la revisión automática (en lugar de `gh api`, que admite POST y DELETE).

Uso:
    python tools/ghread.py repos/anthropics/skills
    python tools/ghread.py "repos/owner/repo/commits?path=skills/x&per_page=5"
    python tools/ghread.py "search/repositories?q=fabric+skills&per_page=5"

Token (opcional, sube el límite de peticiones): variable GH_TOKEN o GITHUB_TOKEN; si no hay, se intenta
`gh auth token`. Sin token funciona con el límite anónimo de GitHub.
"""
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

API = "https://api.github.com/"
ALLOWED_PREFIX = ("repos/", "search/", "rate_limit", "users/", "orgs/")
SAFE = re.compile(r"^[A-Za-z0-9_.\-/~%?&=:+,@*]+$")
_token = None


def token() -> str:
    global _token
    if _token is None:
        _token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
        if not _token:
            try:
                r = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=10)
                _token = r.stdout.strip() if r.returncode == 0 else ""
            except (OSError, subprocess.SubprocessError):
                _token = ""
    return _token


def check_path(path: str) -> str:
    path = path.lstrip("/")
    if not path.startswith(ALLOWED_PREFIX) or not SAFE.match(path) or ".." in path:
        raise ValueError(f"ruta no permitida: {path!r}")
    return path


def get(path: str):
    """Devuelve (datos, None) o (None, 'código mensaje'). Nunca lanza por errores de red."""
    try:
        url = API + check_path(path)
    except ValueError as exc:
        return None, str(exc)
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "skills-index-ghread",
               "X-GitHub-Api-Version": "2022-11-28"}
    if token():
        headers["Authorization"] = f"Bearer {token()}"
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8")), None
    except urllib.error.HTTPError as exc:
        return None, f"{exc.code} {exc.reason}"
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        return None, f"red: {exc}"


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    data, err = get(sys.argv[1])
    if err:
        print(f"ERROR {err}", file=sys.stderr)
        sys.exit(1)
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(data, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
