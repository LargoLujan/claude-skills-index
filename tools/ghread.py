"""READ-ONLY GitHub client.

It only sends GET requests to https://api.github.com. There is no way to create, modify or delete anything with
this file, even if the token in use has write permissions. It is the only GitHub access the unattended review is
allowed to run (instead of `gh api`, which accepts POST and DELETE).

Usage:
    python tools/ghread.py repos/anthropics/skills
    python tools/ghread.py "repos/owner/repo/commits?path=skills/x&per_page=5"
    python tools/ghread.py "search/repositories?q=fabric+skills&per_page=5"
    python tools/ghread.py "repos/owner/repo/compare/<commit>...<branch>" --fields ahead_by,commits.commit.message,files.filename
    python tools/ghread.py "repos/owner/repo/contents/path/file.json" --fields plugins.name

--fields keeps only those keys (dotted for nested ones, applied to every item of a list), so a large answer fits.
A file from the contents API is printed decoded; if it is JSON, --fields applies to it too.

Token (optional, raises the rate limit): GH_TOKEN or GITHUB_TOKEN; if neither is set, `gh auth token` is tried.
Without a token it works within GitHub's anonymous limit.
"""
import base64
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
    """Only paths under the allowed prefixes. `.` and `..` segments could climb out of them, so they are refused,
    also when the dots or the slashes are percent-encoded; `...` inside a segment is fine (`compare/<base>...<head>`)."""
    path = path.lstrip("/")
    plain = path.split("?", 1)[0].lower().replace("%2e", ".").replace("%2f", "/").replace("%5c", "/")
    segments = plain.split("/")
    if not path.startswith(ALLOWED_PREFIX) or not SAFE.match(path) or any(s in (".", "..") for s in segments):
        raise ValueError(f"path not allowed: {path!r}")
    return path


def get(path: str):
    """Returns (data, None) or (None, 'code message'). Never raises on network errors."""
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
        return None, f"network: {exc}"


def decoded(data):
    """A file from the contents API comes base64-encoded: return its text, or its JSON when it parses."""
    if not (isinstance(data, dict) and data.get("encoding") == "base64" and isinstance(data.get("content"), str)):
        return data
    try:
        text = base64.b64decode(data["content"]).decode("utf-8")
    except (ValueError, UnicodeDecodeError):
        return data
    try:
        return json.loads(text)
    except ValueError:
        return text


def project(data, fields):
    """Keep only these keys (`a.b` for nested ones) in an object, or in every object of a list."""
    if isinstance(data, list):
        return [project(x, fields) for x in data]
    if not isinstance(data, dict):
        return data
    groups = {}
    for f in fields:
        head, _, rest = f.partition(".")
        groups.setdefault(head, []).append(rest)
    return {h: data[h] if "" in rest else project(data[h], rest) for h, rest in groups.items() if h in data}


def main():
    args = sys.argv[1:]
    fields = None
    if len(args) == 3 and args[1] == "--fields":
        fields = [f.strip() for f in args[2].split(",") if f.strip()]
        args = args[:1]
    if len(args) != 1:
        print(__doc__)
        sys.exit(2)
    data, err = get(args[0])
    if err:
        print(f"ERROR {err}", file=sys.stderr)
        sys.exit(1)
    data = decoded(data)
    if fields:
        data = project(data, fields)
    sys.stdout.reconfigure(encoding="utf-8")
    print(data if isinstance(data, str) else json.dumps(data, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
