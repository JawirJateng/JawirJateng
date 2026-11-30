"""One-off helper: install the push-notify workflow in the project repositories.

Not part of the build. It creates `.github/workflows/notify-profile.yml` in each
listed repository and stores PROFILE_DISPATCH_TOKEN as an Actions secret there,
so a push in a project triggers a profile rebuild. Runs from the owner's machine
with their stored GitHub credential; never commit a token.
"""
import base64
import json
import subprocess
import sys
import urllib.error
import urllib.request

API = "https://api.github.com"
PROFILE_REPO = "JawirJateng/JawirJateng"
SECRET = "PROFILE_DISPATCH_TOKEN"

WORKFLOW = """name: Notify profile

on:
  push:
    branches: [main, master]

permissions:
  contents: read

jobs:
  notify:
    runs-on: ubuntu-latest
    steps:
      - name: Send repository_dispatch to the profile repository
        env:
          TOKEN: ${{ secrets.PROFILE_DISPATCH_TOKEN }}
        run: |
          curl -sS -X POST \\
            -H "Authorization: Bearer $TOKEN" \\
            -H "Accept: application/vnd.github+json" \\
            -H "User-Agent: profile-dispatch" \\
            "https://api.github.com/repos/JawirJateng/JawirJateng/dispatches" \\
            -d '{"event_type":"profile-update"}'
"""


def credential():
    out = subprocess.run(["git", "credential", "fill"],
                         input="protocol=https\nhost=github.com\n\n",
                         capture_output=True, text=True).stdout
    for line in out.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1]
    raise SystemExit("no stored GitHub credential")


def api(token, method, path, payload=None):
    request = urllib.request.Request(
        f"{API}{path}",
        data=None if payload is None else json.dumps(payload).encode(),
        headers={"Authorization": f"Bearer {token}",
                 "Accept": "application/vnd.github+json",
                 "User-Agent": "profile-setup",
                 "Content-Type": "application/json"},
        method=method)
    try:
        with urllib.request.urlopen(request, timeout=40) as response:
            body = response.read().decode()
            return response.status, json.loads(body) if body else None
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode()[:300]


def put_workflow(token, repo):
    content = base64.b64encode(WORKFLOW.encode()).decode()
    path = "/repos/%s/contents/.github/workflows/notify-profile.yml" % repo
    status, existing = api(token, "GET", path)
    payload = {"message": "chore: notify profile on push",
               "content": content,
               "branch": "main"}
    if status == 200 and existing:
        payload["sha"] = existing["sha"]
    return api(token, "PUT", path, payload)


def put_secret(token, repo, secret):
    from nacl import encoding, public
    status, key = api(token, "GET", f"/repos/{repo}/actions/secrets/public-key")
    if status != 200:
        return status, key
    sealed = public.SealedBox(public.PublicKey(key["key"].encode(), encoding.Base64Encoder())
                              ).encrypt(secret.encode())
    return api(token, "PUT", f"/repos/{repo}/actions/secrets/{SECRET}",
               {"encrypted_value": base64.b64encode(sealed).decode(),
                "key_id": key["key_id"]})


def main():
    repos = sys.argv[1:]
    if not repos:
        raise SystemExit("usage: setup_notify.py <owner/repo> ...")
    token = credential()
    for repo in repos:
        print(repo, "workflow", put_workflow(token, repo)[0],
              "secret", put_secret(token, repo, token)[0])


if __name__ == "__main__":
    main()
