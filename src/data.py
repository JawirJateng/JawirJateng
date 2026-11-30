"""GitHub data: REST + GraphQL with retries, backoff and rate-limit handling."""
import datetime
import json
import os
import re
import time
import urllib.error
import urllib.request

API = "https://api.github.com"
GRAPHQL = "https://api.github.com/graphql"
UA = "profile-readme-generator"

CALENDAR_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


class GitHubError(RuntimeError):
    pass


class GitHub:
    def __init__(self, token=None, sleep=time.sleep):
        self.token = token or os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        self._sleep = sleep

    def _request(self, url, payload=None, attempts=4, ok=(200,)):
        headers = {"User-Agent": UA, "Accept": "application/vnd.github+json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        data = None
        if payload is not None:
            data = json.dumps(payload).encode()
            headers["Content-Type"] = "application/json"

        last = None
        for attempt in range(attempts):
            try:
                req = urllib.request.Request(url, data=data, headers=headers)
                with urllib.request.urlopen(req, timeout=45) as response:
                    return json.loads(response.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                last = exc
                body = exc.read().decode("utf-8", "replace")[:300]
                if exc.code in (403, 429):
                    wait = 30
                    reset = exc.headers.get("X-RateLimit-Reset")
                    if reset:
                        try:
                            wait = max(5, min(120, int(reset) - int(time.time()) + 2))
                        except ValueError:
                            wait = 30
                    print(f"rate limited ({exc.code}); sleeping {wait}s")
                    self._sleep(wait)
                    continue
                if 500 <= exc.code < 600:
                    self._sleep(2 ** attempt)
                    continue
                raise GitHubError(f"GitHub API {exc.code}: {body}") from exc
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
                last = exc
                self._sleep(2 ** attempt)
        raise GitHubError(f"GitHub API failed after {attempts} attempts: {last}")

    def user(self, login):
        return self._request(f"{API}/users/{login}")

    def repos(self, login):
        out, page = [], 1
        while True:
            chunk = self._request(
                f"{API}/users/{login}/repos?per_page=100&page={page}&sort=updated&type=owner")
            if not isinstance(chunk, list) or not chunk:
                break
            out.extend(chunk)
            if len(chunk) < 100:
                break
            page += 1
        return out

    def pull_requests(self, login):
        """Total pull requests authored by the user (search API)."""
        payload = self._request(
            f"{API}/search/issues?q=author:{login}+type:pr&per_page=1")
        return int(payload.get("total_count", 0))

    def commits(self, login):
        """Commits authored in the last 12 months.

        `contributionsCollection.totalCommitContributions` already covers the
        trailing year, so the search fallback is filtered to the same window.
        Both count only default-branch commits, which is what the label claims.
        """
        data = self.graphql(CALENDAR_QUERY, {"login": login})
        try:
            value = data["user"]["contributionsCollection"]["totalCommitContributions"]
        except (TypeError, KeyError):
            value = None
        if value is not None:
            return int(value), "graphql: totalCommitContributions (last 12 months)"

        since = (datetime.date.today() - datetime.timedelta(days=365)).isoformat()
        payload = self._request(
            f"{API}/search/commits?q=author:{login}+committer-date:%3E%3D{since}&per_page=1")
        return (int(payload.get("total_count", 0)),
                "search/commits, last 12 months (default branches only)")

    def recent_commits(self, login, per_repo=2, limit=6):
        """Newest commits of the user's most recently pushed repositories.

        The events feed carries no commit messages for some accounts, so the
        repository list plus the commits endpoint is used instead: it returns
        real commit subjects and works with or without a token.
        """
        repos = [r for r in self.repos(login)
                 if not r.get("fork") and r.get("pushed_at")
                 and (r.get("name") or "").lower() != login.lower()]
        repos.sort(key=lambda r: r["pushed_at"], reverse=True)

        out = []
        for repo in repos:
            if len(out) >= limit:
                break
            try:
                payload = self._request(
                    f"{API}/repos/{repo['full_name']}/commits?per_page={per_repo}")
            except GitHubError as exc:
                print(f"warning: commits unavailable for {repo['name']}: {exc}")
                continue
            for item in payload if isinstance(payload, list) else []:
                message = (item.get("commit", {}).get("message") or "").splitlines()
                if message:
                    out.append((repo["name"], message[0].strip()))
        return out[:limit]

    def graphql(self, query, variables):
        if not self.token:
            return None
        payload = self._request(GRAPHQL, {"query": query, "variables": variables})
        if not payload or "errors" in payload:
            print(f"graphql unusable: {payload and payload['errors']}")
            return None
        return payload.get("data")

    def calendar(self, login):
        """Contribution calendar.

        Primary source is the GraphQL contribution calendar, which needs a token.
        Without a token the public contribution page is parsed instead; that page
        only exposes public contributions, so the result is flagged honestly.
        """
        data = self.graphql(CALENDAR_QUERY, {"login": login})
        try:
            cal = data["user"]["contributionsCollection"]["contributionCalendar"]
        except (TypeError, KeyError):
            cal = None
        if cal:
            days = [(d["date"], int(d["contributionCount"]))
                    for week in cal["weeks"] for d in week["contributionDays"]]
            return {"source": "graphql: contributionsCollection.contributionCalendar",
                    "private": bool(self.token), "days": days,
                    "total": int(cal["totalContributions"])}

        url = f"https://github.com/users/{login}/contributions"
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=45) as response:
                html = response.read().decode("utf-8", "replace")
        except Exception as exc:
            print(f"warning: contribution page unavailable: {exc}")
            return {"source": "unavailable", "private": False, "days": [], "total": 0}

        pairs = re.findall(
            r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"[^>]*>'
            r'.*?<tool-tip[^>]*>([^<]*)</tool-tip>',
            html, re.S)
        days = []
        for day, _level, tooltip in pairs:
            days.append((day, _count(tooltip)))
        if not days:
            print("warning: contribution page had no parseable days")
            return {"source": "unavailable", "private": False, "days": [], "total": 0}
        return {"source": "public contribution page (public contributions only)",
                "private": False, "days": days, "total": sum(count for _, count in days)}


def _count(tooltip):
    if "No contributions" in tooltip:
        return 0
    match = re.match(r"(\d+)\s+contribution", tooltip.strip())
    return int(match.group(1)) if match else 0
